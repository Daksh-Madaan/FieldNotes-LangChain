from chat import inference, Conversations, engine
from sqlalchemy import Text, create_engine, select, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

while(True):
    print("1.New Chat\n2.Old Chat")
    choice = input("Enter Your Choice: ")
    match choice:
        case '1':
            chatID = None
            with Session(engine) as session:
                chat = Conversations(
                    title = 'New Chat'
                )
                session.add(chat)
                session.commit()
                chatID = chat.id
            inference(chatID)
        case '2':
            chatID = None
            with Session(engine) as session:
                statement = (
                    select(Conversations).order_by(Conversations.id)
                )
            for chat in session.scalars(statement):
                print(f"{chat.id} - {chat.title}")

            chatIdInput = int(input("Enter ChatID "))
            inference(chatIdInput)
                                