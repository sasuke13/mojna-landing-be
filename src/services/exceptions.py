class ReferralLinkNotFoundError(Exception):
    def __init__(self, link_id: str) -> None:
        self.link_id = link_id
        super().__init__(f"Referral link not found: {link_id}")


class CalComWebhookSignatureError(Exception):
    """Raised when a Cal.com webhook signature is missing or invalid."""
