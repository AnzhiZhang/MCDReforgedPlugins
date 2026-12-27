from mcdreforged.api.utils.serializer import Serializable


class Config(Serializable):
    base_url: str = 'https://api.openai.com/v1'
    api_key: str = ''
    model: str = 'gpt-4o-mini'
    timeout: float = 10.0
    temperature: float = 0.0
    max_tokens: int = 1024
    cache_size: int = 512
