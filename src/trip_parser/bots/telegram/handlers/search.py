
from aiogram import Router
from aiogram.types import Message

from trip_parser.database.models import User
from trip_parser.llm.agent import PoPutiAgent


router = Router(name="message")


@router.message()
async def start_handler(
    message: Message,
    user: User | None,
    agent: PoPutiAgent,
):
    if not message.text:
        await message.answer("Пожалуйста, отправьте текстовое сообщение.")
        return

    parsed_result_schema = await agent.parse_search(
        search=message.text,
        conversation_id=str(user.id if user else message.from_user.id),
    )

    if parsed_result_schema.result is None:
        await message.answer(parsed_result_schema.answer)
    else:
        await message.answer(str(parsed_result_schema.result))
