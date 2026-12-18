from vkbottle import BaseMiddleware
from vkbottle.bot import Message

class AgentMiddleware(BaseMiddleware[Message]):
    agent = None
    
    """Для передачи агента в контекст сообщений"""
    async def pre(self):
        self.send({"agent": self.agent})
    
    @classmethod
    def set_agent(cls, agent):
        cls.agent = agent
        