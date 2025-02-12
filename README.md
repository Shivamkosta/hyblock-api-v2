```js
src/
├── app/
│   ├── api/
│   │   └── v2/
│   │       ├── endpoints/
│   │       │   └── indicators/
│   │       │       ├── funding_rate.py
│   │       │       ├── global_cvd.py
│   │       │       ├── klines.py
│   │       │       └── orderbook.py
│   │       └── routers.py
│   ├── controllers/
│   │   ├── funding_rate.py
│   │   ├── global_cvd.py
│   │   ├── klines.py
│   │   └── orderbook.py
│   ├── core/
│   │   ├── utilities/
│   │   │   ├── data_helper.py
│   │   │   ├── db_helper.py
│   │   │   ├── __init__.py
│   │   │   ├── redis_helper.py
│   │   │   └── time_helper.py
│   │   ├── config.py
│   │   ├── constants.py
│   │   ├── database.py
│   │   ├── enums.py
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   ├── redis.py
│   │   └── security.py
│   ├── schemas/
│   │   ├── common/
│   │   │   ├── base_request.py
│   │   │   ├── __init__.py
│   │   │   └── time_range.py
│   │   ├── cvd.py
│   │   ├── funding_rate.py
│   │   ├── __init__.py
│   │   ├── klines.py
│   │   └── orderbook.py
│   ├── __init__.py
│   └── main.py
├── tests/
└── __init__.py
```