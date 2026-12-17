from langchain.chat_models import init_chat_model
from langchain.messages import ToolMessage, AIMessage, HumanMessage
import os
from dotenv import load_dotenv
from sqlalchemy import Text, create_engine, select, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


load_dotenv()

os.environ['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API')
ACTIVE_CHAT_ID = None

class Base(DeclarativeBase):
    pass

class Conversations(Base):
     __tablename__ = "conversations"
     id: Mapped[int] = mapped_column(primary_key=True)
     title: Mapped[str] = mapped_column(Text)

class StoredMessage(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    convoID: Mapped[int] = mapped_column(ForeignKey(Conversations.id))
    role: Mapped[str]
    content: Mapped[str] = mapped_column(Text)

engine = create_engine("sqlite:///frogbot-practice.db")
Base.metadata.create_all(engine)

frog = init_chat_model(
    "openrouter/free",
    model_provider="openrouter",
)

def inference(convoID: int):
    ACTIVE_CHAT_ID = convoID
    while(True):
        messages = []
        title = None
        userInput = input("Prompt Here . . . ")
        with Session(engine) as session:
            message = StoredMessage(
                convoID = ACTIVE_CHAT_ID,
                role = "user",
                content = userInput,
            )
            session.add(message)
            session.commit()

        with Session(engine) as session:
                statement = (
                    select(StoredMessage).where(StoredMessage.convoID == ACTIVE_CHAT_ID).order_by(StoredMessage.id.desc()).limit(5)
                )
                for message in session.scalars(statement):
                    if message.role == "user":
                        messages.append(HumanMessage(message.content))
                    else:
                        messages.append(AIMessage(message.content))

        response = frog.invoke(messages)
        print(response.content)

        with Session(engine) as session:
                message = StoredMessage(
                    convoID = ACTIVE_CHAT_ID,
                    role = "AI",
                    content = response.content,
                )
                session.add(message)
                session.commit()
        if len(messages) == 1:
            title = frog.invoke([messages[0],HumanMessage("give me a short title to name this conversation based on the first user message,(just the title, nothing else to be returned in the message)")])

            with Session(engine) as session:
                chat = session.get(Conversations, ACTIVE_CHAT_ID)
                if chat is None: print("No Convo Found")
                else:
                    chat.title = title.content
                    session.commit()