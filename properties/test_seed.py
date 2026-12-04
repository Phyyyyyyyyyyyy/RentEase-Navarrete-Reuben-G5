"""The deploy build runs the seed commands on every deploy, so they must be safe to repeat."""
from io import StringIO

from django.contrib.auth import authenticate
from django.core.management import call_command
from django.test import TestCase

from accounts.models import User
from payments.models import Payment
from properties.models import Application, Property, Unit


class SeedCommandTests(TestCase):
    def seed(self):
        out = StringIO()
        call_command('seed_demo_users', stdout=out)
        call_command('seed_demo_properties', stdout=out)
        return out.getvalue()

    def test_one_test_account_per_role(self):
        self.seed()
        for role in User.Role.values:
            user = User.objects.get(role=role)
            self.assertEqual(authenticate(username=user.username, password='RentEase@2026'), user)

    def test_sample_data_for_core_feature_and_payments(self):
        self.seed()
        self.assertEqual(Property.objects.count(), 3)
        self.assertEqual(Unit.objects.count(), 7)
        tenant = User.objects.get(username='tenant')
        self.assertTrue(Application.objects.filter(tenant=tenant, status=Application.Status.PENDING).exists())
        tenancy = Application.objects.get(tenant=tenant, status=Application.Status.APPROVED)
        self.assertEqual(tenancy.unit.status, Unit.Status.OCCUPIED)
        self.assertEqual(sorted(tenancy.payments.values_list('status', flat=True)),
                         [Payment.Status.CONFIRMED, Payment.Status.PENDING])
        self.assertTrue(User.objects.get(username='owner').accepts_gcash)

    def test_running_again_creates_nothing_new(self):
        self.seed()
        counts = [m.objects.count() for m in (User, Property, Unit, Application, Payment)]
        output = self.seed()
        self.assertEqual([m.objects.count() for m in (User, Property, Unit, Application, Payment)], counts)
        self.assertNotIn('create', output)
