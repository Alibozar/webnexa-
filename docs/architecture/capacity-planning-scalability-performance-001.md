# WEBNEXA — Capacity Planning, Scalability va Performance Architecture

**Hujjat ID:** WEBNEXA-ARCH-PERF-001  
**Holat:** Arxitektura hujjati / target design  
**Branch:** `fix/audit-remediation-2026-12`

## 1. Maqsad va qamrov

WEBNEXA uchun yuklama o‘sishini rejalashtirish, xizmat javob vaqtini o‘lchash, resurslarni to‘g‘ri ajratish, bottleneck’larni aniqlash va bosqichma-bosqich masshtablash yo‘lini belgilash. Ushbu hujjat real benchmark natijasi yoki server quvvati kafolati emas.

## 2. Joriy arxitektura dalillari

Tekshirilgan fayllar: `docker-compose.yml`, `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/db.py`, `backend/requirements.txt`, `package.json`, `next.config.ts`, `README.md`.

- Frontend: Next.js 16 / React 19, production start/build/lint scripts.
- Backend: FastAPI, Uvicorn, SQLAlchemy async, asyncpg, PostgreSQL 16 va Alembic.
- API router’lari bitta FastAPI ilovasiga biriktirilgan; hozirgi backend — modular monolith.
- Docker Compose’da db, api, worker va web xizmatlari bor.
- DB engine’da `pool_pre_ping=True` bor, lekin pool size/overflow/timeout parametrlari ko‘rsatilmagan.
- Worker poll interval default 3 soniya, batch size 25.
- Compose’da DB healthcheck bor; API, worker va web uchun alohida healthcheck’lar ko‘rsatilmagan.
- Redis, distributed cache, message broker va load balancer konfiguratsiyasi tekshirilgan manbalarda aniqlanmadi.
- Monitoring/metrics va load-test natijalari mavjudligi tasdiqlanmadi.
- README production DB, payment gateway, email/Telegram va object storage ulanmaganini bildiradi.

## 3. Yuklama profillari

Haqiqiy trafik ma’lumoti yo‘qligi sababli foydalanuvchi soni yoki RPS’ni fakt sifatida belgilash mumkin emas. Quyidagi ssenariylar capacity test uchun boshlang‘ich test profillaridir:

| Profil | Virtual foydalanuvchi | Test davomiyligi | Maqsad |
|---|---:|---:|---|
| Smoke | 5 | 5 daqiqa | Asosiy endpoint ishlashi |
| Baseline | 20 | 15 daqiqa | Boshlang‘ich latency |
| Normal | 50 | 30 daqiqa | Kutiladigan ish rejimini modellashtirish |
| Stress | 100 | 15 daqiqa | Bottleneck topish |
| Spike | 20 → 100 | 5 daqiqa | Keskin trafik o‘sishi |
| Soak | 30 | 2 soat | Memory/connection leak va barqarorlik |

Bu sonlar biznesning prognoz qilingan foydalanuvchilari emas; test boshlang‘ichlari. Real trafik va maqsadli konversiya asosida yangilansin.

## 4. SLO va performance mezonlari

Quyidagi ko‘rsatkichlar taklif etiladigan dastlabki SLO bo‘lib, biznes egasi va texnik jamoa tomonidan tasdiqlanishi kerak:

| Ko‘rsatkich | Taklif etiladigan maqsad |
|---|---:|
| Public GET API p95 | < 500 ms |
| Authenticated API p95 | < 700 ms |
| API error rate | < 1% |
| Web LCP p75 | < 2.5 s |
| DB connection saturation | < 80% |
| CPU sustained | < 70% |
| Memory sustained | < 80% |

Latency server-side va client-side alohida o‘lchansin. Tashqi email/Telegram provayderlarining javob vaqti asosiy API latency’ga qo‘shib yuborilmasin.

## 5. Database capacity

- PostgreSQL connection pool parametrlari explicit belgilanib, umumiy maksimal ulanishlar barcha API replica va worker’lar bo‘yicha hisoblab chiqilsin.
- Pool size, max overflow, pool timeout va recycle qiymatlari load-test bilan tanlansin.
- DB CPU, RAM, disk IOPS, storage growth, active/idle connections va slow query kuzatilsin.
- Tez-tez ishlatiladigan filter/join/order ustunlari uchun query plan tekshirilsin; indeks faqat EXPLAIN ANALYZE va real workload dalili bilan qo‘shilsin.
- N+1 query, keraksiz SELECT *, katta pagination offset va uzoq tranzaksiyalar bartaraf etilsin.
- Katta ro‘yxatlar cursor/keyset pagination bilan berilsin.
- Connection pool’ni ko‘paytirish DB sig‘imini oshirmasligi mumkin; DB server limitlari bilan muvofiqlashtirilsin.

## 6. API va worker optimallashtirish

- Uzoq davom etadigan email/Telegram va boshqa fon vazifalari request lifecycle’dan ajratilsin.
- Worker batch size va polling interval real navbat uzunligi, DB lock contention va provayder limitlari bilan sozlansin.
- Retry exponential backoff va jitter bilan; poison message uchun dead-letter yoki manual review mexanizmi bo‘lsin.
- Idempotency muhim yozish endpoint’larida saqlansin.
- Katta fayllar API process xotirasiga to‘liq yuklanmasin; object storage’ga to‘g‘ridan-to‘g‘ri upload ko‘rib chiqilsin.
- API timeout, request body size va rate limit aniq belgilanib, abuse holatlari kuzatilsin.

## 7. Cache strategiyasi

Redis hozirgi tekshirilgan konfiguratsiyada aniqlanmadi. Cache faqat profiling natijasi bilan joriy etilsin.

Tavsiya:
- Avval CDN/browser cache orqali statik frontend asset’larni cache qilish.
- O‘zgarmas yoki kam o‘zgaradigan public xizmat/pricing kontentiga qisqa TTL.
- User-specific CRM/finance ma’lumotlarini noto‘g‘ri shared cache’ga tushirmaslik.
- Cache key’da tenant/user/locale va permission konteksti hisobga olinsin.
- Invalidation va stale-data siyosati yozilsin.
- Cache outage bo‘lsa DB’ga nazoratli fallback va stampede protection bo‘lsin.

## 8. Horizontal va vertical scaling

### Hozirgi bosqich
Bitta Compose deployment kichik boshlang‘ich muhit uchun ishlatilishi mumkin, ammo production HA yoki autoscaling deb hisoblanmaydi.

### Keyingi bosqich
1. Web va API statelessligini tasdiqlash.
2. Fayl/session holatini lokal diskdan tashqi storage yoki mos xizmatga chiqarish.
3. Reverse proxy/load balancer ortida bir nechta API replica.
4. Worker replica sonini navbat throughput’i va DB quvvatiga qarab alohida oshirish.
5. PostgreSQL’ni alohida boshqariladigan yoki alohida hostdagi xizmatga ko‘chirish.
6. Redis cache/coordination zarurati isbotlansa alohida joriy etish.
7. DB read replica faqat read-heavy workload va consistency talablari tahlilidan keyin.

## 9. Resource sizing usuli

Server uchun aniq vCPU/RAM tavsiyasi berishdan oldin quyidagilar o‘lchansin:
- API p95/p99 va RPS;
- CPU utilization va throttling;
- RSS memory va container OOM;
- DB query latency, active connections va IOPS;
- worker queue depth va processing duration;
- frontend TTFB/LCP;
- storage growth va backup throughput.

Boshlang‘ich muhit uchun resurs tanlovi benchmarkdan keyin belgilanadi. Bir hostda DB, API, worker va web birga ishlasa, CPU/RAM contention alohida kuzatiladi. Production server parametrlari real o‘lchovsiz qat’iy tavsiya qilinmaydi.

## 10. Load testing va profiling

- K6 yoki Locust bilan test ssenariylari yaratiladi.
- Test ma’lumotlari production shaxsiy ma’lumotlaridan olinmaydi.
- Endpoint’lar: login, public pages/API, lead submit, CRM list, project list, finance read, document metadata va notification worker.
- Testdan oldin baseline, test davomida p50/p95/p99, RPS, error rate, CPU/RAM/DB metrikalari yoziladi.
- Testdan keyin query plan va profiling asosida optimallashtirish.
- Stress test production’da emas, staging yoki izolyatsiyalangan muhitda o‘tkaziladi.

## 11. Capacity alert chegaralari

Dastlabki alert threshold’lar, tasdiqlanishi va tuning talab qiladi:
- CPU > 80% 10 daqiqa.
- Memory > 85% 10 daqiqa.
- Disk > 80%.
- DB connections > 80% limit.
- API 5xx > 2% 5 daqiqa.
- p95 latency SLO’dan 10 daqiqa yuqori.
- Worker queue age > 5 daqiqa yoki queue depth uzluksiz o‘sishi.

Alertlar actionable bo‘lsin: service, environment, threshold, runbook link va mas’ul shaxs ko‘rsatiladi.

## 12. Qabul mezonlari

- [ ] Real trafik prognozi va peak factor tasdiqlangan.
- [ ] SLO’lar biznes tomonidan tasdiqlangan.
- [ ] Baseline/load/stress/spike/soak testlar staging’da bajarilgan.
- [ ] p50/p95/p99, RPS, error rate va resurslar qayd etilgan.
- [ ] DB pool va query’lar workload asosida sozlangan.
- [ ] Worker throughput va retry mexanizmi tekshirilgan.
- [ ] Cache joriy etilsa invalidation va access isolation testlangan.
- [ ] Scale-out va rollback runbook mavjud.
- [ ] Alertlar va dashboardlar ishlaydi.
- [ ] Capacity test natijalari release qaroriga biriktirilgan.

## 13. Ochiq qarorlar

1. Kutilayotgan oylik faol foydalanuvchilar va peak concurrent users.
2. Traffic mix: public pages, CRM, finance, documents.
3. SLO va maksimal xarajat chegarasi.
4. Hosting/DB topologiyasi va region.
5. HA, multi-zone va read replica ehtiyoji.
6. Load test uchun staging muhit va test data.

## 14. Amalga oshirish chegarasi

Ushbu commit faqat hujjat qo‘shadi. Redis, load balancer, replica, DB tuning, indeks, monitoring, autoscaling yoki load test sozlanmadi va ishga tushirilmadi. Production server yoki DNS o‘zgartirilmadi. Hujjatdagi raqamlar taklif etilgan test/SLO qiymatlari bo‘lib, amaldagi benchmark natijasi emas.
