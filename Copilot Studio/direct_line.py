
import asyncio
import time
from typing import Dict, Optional, Tuple, List

import httpx

from config import (
    DIRECT_LINE_BASE_URL,
    DIRECT_LINE_SECRET,
    POLL_TIMEOUT_SECONDS,
    POLL_INTERVAL_SECONDS,
    SSL_VERIFY,
    validate_config,
)


class DirectLineSession:
    def __init__(self, conversation_id: str, token: str):
        self.conversation_id = conversation_id
        self.token = token
        self.watermark: Optional[str] = None
        self.created_at = time.time()


class DirectLineClient:
    def __init__(self):
        self.base_url = DIRECT_LINE_BASE_URL
        self.sessions: Dict[str, DirectLineSession] = {}

    def _headers(self, token: Optional[str] = None) -> Dict[str, str]:
        bearer = token if token else DIRECT_LINE_SECRET

        return {
            "Authorization": f"Bearer {bearer}",
            "Content-Type": "application/json",
        }

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=30.0,
            verify=SSL_VERIFY,
        )

    async def start_conversation(self) -> DirectLineSession:
        """
        Start a new Direct Line conversation.

        IMPORTANT:
        This calls /conversations directly.
        It does not use /tokens/generate because generating
        a token alone does not start a conversation.
        """

        validate_config()

        url = f"{self.base_url}/v3/directline/conversations"

        async with self._client() as client:
            response = await client.post(
                url,
                headers=self._headers(),
            )

            response.raise_for_status()
            data = response.json()

        conversation_id = data.get("conversationId")
        token = data.get("token")

        if not conversation_id or not token:
            raise RuntimeError(
                "Direct Line response did not contain "
                "conversationId and token."
            )

        session = DirectLineSession(
            conversation_id=conversation_id,
            token=token,
        )

        self.sessions[conversation_id] = session

        return session

    async def get_or_create_session(
        self,
        conversation_id: Optional[str] = None,
    ) -> DirectLineSession:

        if conversation_id and conversation_id in self.sessions:
            return self.sessions[conversation_id]

        return await self.start_conversation()

    async def send_message(
        self,
        session: DirectLineSession,
        text: str,
    ) -> str:

        url = (
            f"{self.base_url}/v3/directline/conversations/"
            f"{session.conversation_id}/activities"
        )

        activity = {
            "type": "message",
            "from": {
                "id": "vscode-user",
                "name": "VS Code User",
            },
            "text": text,
        }

        async with self._client() as client:
            response = await client.post(
                url,
                headers=self._headers(session.token),
                json=activity,
            )

            response.raise_for_status()

            data = response.json()

            return data.get("id", "")

    async def get_response(
        self,
        session: DirectLineSession,
        timeout: float = POLL_TIMEOUT_SECONDS,
        interval: float = POLL_INTERVAL_SECONDS,
    ) -> Tuple[str, Optional[str]]:
        """
        Poll Direct Line until a bot response is received
        or the timeout is reached.
        """

        url = (
            f"{self.base_url}/v3/directline/conversations/"
            f"{session.conversation_id}/activities"
        )

        start_time = time.time()
        collected_replies: List[str] = []

        async with self._client() as client:

            while (time.time() - start_time) < timeout:

                params = {}

                if session.watermark:
                    params["watermark"] = session.watermark

                response = await client.get(
                    url,
                    headers=self._headers(session.token),
                    params=params,
                )

                response.raise_for_status()

                data = response.json()

                activities = data.get("activities", [])

                session.watermark = data.get(
                    "watermark",
                    session.watermark,
                )

                for activity in activities:

                    from_info = activity.get("from", {})
                    from_id = from_info.get("id", "")
                    activity_type = activity.get("type")

                    # Ignore messages sent by our own client.
                    if (
                        from_id != "vscode-user"
                        and activity_type == "message"
                    ):

                        message_text = activity.get("text")

                        if message_text:
                            collected_replies.append(
                                message_text.strip()
                            )

                        # Extract text from Adaptive Cards.
                        for attachment in activity.get(
                            "attachments", []
                        ):

                            if (
                                attachment.get("contentType")
                                == "application/vnd.microsoft.card.adaptive"
                            ):

                                card_content = attachment.get(
                                    "content", {}
                                )

                                for body_item in card_content.get(
                                    "body", []
                                ):

                                    if (
                                        body_item.get("type") == "TextBlock"
                                        and body_item.get("text")
                                    ):

                                        collected_replies.append(
                                            body_item.get("text").strip()
                                        )

                if collected_replies:
                    break

                await asyncio.sleep(interval)

        combined_response = (
            "\n\n".join(collected_replies)
            if collected_replies
            else "No response received from agent within timeout."
        )

        return combined_response, session.watermark
