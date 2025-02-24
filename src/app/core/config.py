from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongo_user_name: str
    mongo_password: str
    mongo_domain: str
    redis_host: str
    redis_port: int
    redis_pass: str
    auth_redis_host: str
    auth_redis_port: int
    auth_redis_pass: str
    enc_key: str
    region: str
    user_pool_id: str
    app_client_id: str
    coin_list_url: str
    jwks_url: str = ""
    auth_token_url: str

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.jwks_url = f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}/.well-known/jwks.json"


settings = Settings()
