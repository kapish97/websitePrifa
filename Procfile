web: python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn artacademy.wsgi --bind 0.0.0.0:$PORT
