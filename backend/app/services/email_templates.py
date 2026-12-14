
def password_reset_template(
    username: str,
    reset_url: str,
) -> str:
    return f"""
    <!DOCTYPE html>
    <html lang="uk">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Відновлення пароля</title>
    </head>
    <body>
        <h2>Вітаємо, {username}!</h2>

        <p>
            Ми отримали запит на відновлення пароля
            для вашого облікового запису.
        </p>

        <p>
            Щоб встановити новий пароль, перейдіть за посиланням:
        </p>

        <p>
            <a href="{reset_url}">Відновити пароль</a>
        </p>

        <p>
            Якщо ви не надсилали цей запит,
            просто проігноруйте цей лист.
        </p>

        <p>З повагою,<br>Bible App</p>
    </body>
    </html>
    """
