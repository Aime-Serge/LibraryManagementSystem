from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone
from loans.models import Loan

class Command(BaseCommand):
    help = 'Sends email reminders for overdue loans.'

    def handle(self, *args, **options):
        overdue_loans = Loan.objects.filter(status='overdue')
        self.stdout.write(f'Found {overdue_loans.count()} overdue loans.')

        for loan in overdue_loans:
            send_mail(
                'Overdue Loan Reminder',
                f'Hi {loan.user.username},\n\n'
                f'This is a reminder that your loan for the book "{loan.book.title}" is overdue.\n'
                f'Due Date: {loan.due_at.strftime("%Y-%m-%d")}\n\n'
                'Please return the book as soon as possible.\n\n'
                'Thank you,\n'
                'The Library Management System',
                'no-reply@librarysystem.com',
                [loan.user.email],
                fail_silently=False,
            )
            self.stdout.write(self.style.SUCCESS(f'Sent reminder to {loan.user.email} for book "{loan.book.title}".'))

        self.stdout.write(self.style.SUCCESS('Finished sending overdue loan reminders.'))

