import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import BotConfig


class EmailSender:
    """Класс для отправки email уведомлений"""

    def __init__(self, config: BotConfig):
        self.config = config
        self.enabled = config.email_enabled

    async def send_feedback_notification(
        self,
        user_id: int,
        username: str,
        user_name: str,
        message: str,
        feedback_id: int = None
    ) -> bool:
        """Отправить уведомление о новой обратной связи"""

        if not self.enabled:
            print("📧 Email отправка отключена")
            return False

        try:
            # Создаем письмо
            msg = MIMEMultipart()
            msg["From"] = self.config.email_username
            msg["To"] = self.config.email_recipient
            msg["Subject"] = f"🚦 Новое обращение в боте ПДД"

            # Формируем тело письма
            body = f"""
            НОВОЕ ОБРАЩЕНИЕ В БОТЕ ПДД

            ID пользователя: {user_id}
            Имя: {user_name or 'Не указано'}
            Username: @{username or 'Нет username'}
            Дата: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

            Текст сообщения:
            {message}
            ================================
            """

            msg.attach(MIMEText(body, "utf-8"))

            # Отправляем через SMTP с SSL
            with smtplib.SMTP_SSL(self.config.email_smtp_host, self.config.email_smtp_port) as server:
                server.login(self.config.email_username, self.config.email_password)
                server.send_message(msg)

            print(f"📧 Email отправлен: от user {user_id}")
            return True

        except Exception as e:
            print(f"❌ Ошибка отправки email: {e}")
            return False

    async def send_statistics_report(self, stats_text: str) -> bool:
        """Отправить статистический отчёт на почту"""

        if not self.enabled:
            print("📧 Email отправка отключена")
            return False

        try:
            msg = MIMEMultipart()
            msg["From"] = self.config.email_username
            msg["To"] = self.config.email_recipient
            msg["Subject"] = "📊 Ежедневная статистика бота ПДД"

            body = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .header {{ background-color: #2c3e50; color: white; padding: 15px; border-radius: 8px; }}
                    .content {{ padding: 20px; }}
                    .stats {{ background-color: #f0f0f0; padding: 15px; border-radius: 5px; }}
                    .footer {{ font-size: 12px; color: #666; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h2>📊 Статистика бота</h2>
                    <p>{datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</p>
                </div>
                <div class="content">
                    <div class="stats">
                        <pre>{stats_text}</pre>
                    </div>
                </div>
                <div class="footer">
                    <p>Бот по изучению ПДД | Автоматический отчёт</p>
                </div>
            </body>
            </html>
            """

            msg.attach(MIMEText(body, "html"))

            with smtplib.SMTP_SSL(self.config.email_smtp_host, self.config.email_smtp_port) as server:
                server.login(self.config.email_username, self.config.email_password)
                server.send_message(msg)

            print(f"📧 Статистика отправлена на почту")
            return True

        except Exception as e:
            print(f"❌ Ошибка отправки статистики: {e}")
            return False