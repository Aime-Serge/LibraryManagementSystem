from django.core.management.base import BaseCommand
from django.utils import timezone
from loans.models import Loan

class Command(BaseCommand):
    help = 'Updates the status of overdue loans to "overdue"'

    def handle(self, *args, **options):
        overdue_loans = Loan.objects.filter(
            status='borrowed',
            due_at__lt=timezone.now()
        )
        
        updated_count = overdue_loans.update(status='overdue')

        self.stdout.write(self.style.SUCCESS(f'Successfully updated {updated_count} loans to overdue.'))
