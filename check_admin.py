import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'insurance_system.settings')
django.setup()

from django.test import Client
c = Client()
c.login(username='admin', password='admin@12345')

response = c.get('/admin/core/')
print(f"Status: {response.status_code}")
if response.status_code != 200:
    print(response.content.decode())
