
# internStudent

## Жоба туралы

internStudent — студенттерге тағылымдама табуға және жұмыс
берушілерге жас мамандарды іздеуге арналған веб-платформа.

Ұраны: Мансабыңды бүгін баста!

## Жобаның мақсаты

Студенттер мен жұмыс берушілерді бір цифрлық платформада
байланыстыру және тағылымдама іздеу процесін жеңілдету.

## Негізгі функциялар

- Студенттерді тіркеу және авторизациялау
- Жұмыс берушілерді тіркеу
- Тағылымдамаларды іздеу және сүзгілеу
- Тағылымдамаға өтінім беру
- Жеке кабинет
- Тағылымдама жариялау
- Admin панелі
- TAM, SAM, SOM нарықтық талдауы
- Пайдаланушылардан сауалнама алу
- Байланыс формасы
- Мобильді құрылғыларға бейімделген интерфейс

## Қолданылған технологиялар

- Python
- Flask
- HTML5
- CSS3
- JavaScript
- PostgreSQL 16
- Docker
- Docker Compose
- Nginx
- Gunicorn
- Cloudflare Tunnel
- Git және GitHub

## Жүйе архитектурасы

Browser → Nginx → Web / Web Replica → PostgreSQL Primary

PostgreSQL Primary → PostgreSQL Standby

## Жобаны іске қосу

1. Репозиторийді жүктеу.
2. .env.example негізінде .env файлын жасау.
3. Құпиясөздер мен құпия кілттерді орнату.
4. Docker Desktop бағдарламасын іске қосу.

```bash
docker compose up -d --build
```

Admin аккаунтын жасау:

```bash
docker compose exec web flask --app app init-admin
```

## Жергілікті мекенжайлар

- Басты бет: http://localhost:8085
- Admin: http://localhost:8085/admin/project
- Health: http://localhost:8085/health
- Survey: http://localhost:8085/survey

## Интернетке жариялау

```bash
docker compose --profile public up -d
docker compose logs --tail=50 cloudflared
```

## Қауіпсіздік

- Құпиясөздерді хэштеу
- CSRF қорғанысы
- Рөлдер бойынша қолжетімділікті шектеу
- Құпия ақпараттарды .env файлында сақтау
- PostgreSQL сыртқы портын жарияламау

## Шектеулер

- Жоба MVP нұсқасында әзірленген.
- Тағылымдамалардың бастапқы деректері демонстрациялық.
- PostgreSQL автоматты failover механизмі қарастырылмаған.
- Cloudflare Quick Tunnel уақытша URL береді.
- Нарықтық болжамдар нақты зерттеумен расталуы қажет.
- Жаңа ортада PostgreSQL желілік рұқсаттарын тексеру қажет.

## Жоба мәртебесі

MVP — Minimum Viable Product.

2026 жыл.
