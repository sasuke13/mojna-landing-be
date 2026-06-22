from src.models.form_submissions import Submission
from src.repositories.base import BaseRepository


class SubmissionRepository(BaseRepository):
    def add(self, submission: Submission) -> Submission:
        self._session.add(submission)
        return submission

    async def save(self, submission: Submission) -> Submission:
        self.add(submission)
        await self.commit()
        await self.refresh(submission)
        return submission
