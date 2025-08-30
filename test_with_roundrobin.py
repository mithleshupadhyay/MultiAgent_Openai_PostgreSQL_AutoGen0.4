import asyncio
from pg_utils import init_pool
from multi_agent_chats import GroupChat
import os
import pwinput


if __name__ == "__main__":

    pw = os.getenv('POSTGRES_PASSWORD') or os.getenv('POSTGRES_DTXS_PASSWORD')
    if not pw:
        pw = pwinput.pwinput(prompt='Enter your PostgreSQL db password: ', mask='*')
    connection_pool = init_pool(pw)
    groupchat = GroupChat(connection_pool)
    q = input("Ask a question: ") # Get user input for the query

    asyncio.run(groupchat.init_roundrobin(q))
    asyncio.run(groupchat.close_connection())
