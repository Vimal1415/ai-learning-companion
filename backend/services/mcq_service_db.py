# backend/services/mcq_service.py

import uuid
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.mcq_model import MCQDB
from backend.models.question import MCQ


class MCQService:

    @staticmethod
    async def save_mcq(mcq: MCQ, session: AsyncSession):
        """
        Save a new MCQ into the database.
        """
        mcq_id = mcq.id or str(uuid.uuid4())

        mcq_db = MCQDB(
            id=mcq_id,
            question=mcq.question,
            options=mcq.options,
            correct=mcq.correct,
            skill_tags=mcq.skill_tags,
            difficulty=mcq.difficulty,
            chunk_indices=mcq.chunk_indices,
            pdf_id=None
        )

        session.add(mcq_db)
        await session.commit()
        await session.refresh(mcq_db)
        return mcq_db


    @staticmethod
    async def get_mcq_by_id(mcq_id: str, session: AsyncSession):
        """
        Fetch MCQ by id.
        """
        result = await session.execute(select(MCQDB).where(MCQDB.id == mcq_id))
        mcq = result.scalars().first()
        return mcq


    @staticmethod
    async def get_mcqs_by_pdf(pdf_id: str, session: AsyncSession):
        """
        Fetch all MCQs linked to a particular PDF/document.
        """
        result = await session.execute(select(MCQDB).where(MCQDB.pdf_id == pdf_id))
        return result.scalars().all()


    @staticmethod
    async def get_all_mcqs(session: AsyncSession):
        """
        Fetch every MCQ (for quiz generation).
        """
        result = await session.execute(select(MCQDB))
        return result.scalars().all()
