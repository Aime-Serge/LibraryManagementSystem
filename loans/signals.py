from django.core.mail import send_mail
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Loan

User = get_user_model()

@receiver(post_save, sender=Loan)
def send_admin_notification(sender, instance, created, **kwargs):
    """
    Sends a notification to all admin users when a book is
    borrowed or returned.
    """
    try:
        admins = User.objects.filter(role='admin')
        if not admins:
            return

        admin_emails = [admin.email for admin in admins if admin.email]

        if created:
            # A book was just borrowed
            subject = f'[Library Activity] Book Borrowed: {instance.book.title}'
            message = (
                f'A book has been borrowed from the library.\n\n'
                f'User: {instance.user.username}\n'
                f'Book Title: {instance.book.title}\n'
                f'ISBN: {instance.book.isbn}\n'
                f'Borrowed At: {instance.borrowed_at.strftime("%Y-%m-%d %H:%M")}\n'
            )
        elif instance.status == 'returned' and instance.returned_at:
            # A book was just returned
            subject = f'[Library Activity] Book Returned: {instance.book.title}'
            message = (
                f'A book has been returned to the library.\n\n'
                f'User: {instance.user.username}\n'
                f'Book Title: {instance.book.title}\n'
                f'ISBN: {instance.book.isbn}\n'
                f'Returned At: {instance.returned_at.strftime("%Y-%m-%d %H:%M")}\n'
            )
        else:
            return

        send_mail(
            subject,
            message,
            'no-reply@librarysystem.com',
            admin_emails,
            fail_silently=False,
        )
    except Exception:
        # Avoid crashing the main application if email fails
        pass
