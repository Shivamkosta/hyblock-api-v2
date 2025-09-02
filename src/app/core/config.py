from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongo_uri: str
    redis_host: str
    redis_port: int
    redis_pass: str
    tools_redis_host: str
    tools_redis_port: int
    tools_redis_pass: str
    enc_key: str
    region: str
    user_pool_id: str
    app_client_id: str
    coin_list_url: str
    jwks_url: str = ""
    sqs_url: str = ""
    auth_token_url: str
    account_id: int
    professional_api_queue_name: str
    amazon_auth_url: str
    base_url: str
    products_base_url: str
    rate_limit: str = "600"
    rate_limit_window: str = "60"
    burst_limit: str = "10"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.jwks_url = f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}/.well-known/jwks.json"
        self.sqs_url = f"https://sqs.{self.region}.amazonaws.com/{self.account_id}/{self.professional_api_queue_name}"


settings = Settings()
