# AUTH

## TODO

- [ ] /forgot-password і /reset-password (скидання вимикає всі сесії користувача)
- [ ] /verify-email (підтвердження пошти після реєстрації)
- [ ] /logout-all (вихід на всіх пристроях)
- [ ] /password-change
- [ ] /delete-account
- [ ] ліміт спроб на /login і /forgot-password (slowapi)
- [ ] закривати async_engine у lifespan (`dispose()` після `yield`)
- [ ] get_current_user: 401 для відсутнього користувача, 403 для вимкненого
- [ ] доповнити .env.example (ALGORITHM, REDIS_*, RESEND_API, EMAIL_FROM)
- [ ] міграція для таблиць books і verses
- [ ] прибрати невикористані імпорти в auth.py
- [ ] автотести для register, login, refresh, logout, /me
- [ ] (за бажанням) reuse detection для refresh через family_id

## DONE

- [x] /register: EmailStr і довжина пароля (min 15, max 128)
- [x] /login: перевірка is_active
- [x] /refresh: ротація пари токенів, закриття старої сесії через SET NX
- [x] /logout: вихід за refresh-токеном
- [x] get_current_user: залежність, що повертає User
- [x] /me через get_current_user (після logout дає 401)
- [x] 503 при недоступному Redis у is_session_closed
- [x] прибрано print з паролем бази в alembic/env.py