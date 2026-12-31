# WEBNEXA — API Gateway va servislararo aloqa dizayni
**Hujjat:** API-ARCH-001  
**Versiya:** 1.0 (taklif)  
**Branch:** fix/audit-remediation-2026-12  
**Holat:** Arxitektura hujjati; gateway yoki broker deploy qilinganini anglatmaydi.

## 1. Amaldagi holat auditi
Branchdagi `backend/app/main.py` bitta FastAPI ilovasini yaratadi va health, leads, auth, crm, projects, finance, delivery, portal, documents, notifications hamda notification_verification routerlarini bitta API prefix ostida ro'yxatdan o'tkazadi. Demak, hozirgi backend yagona deploy qilinadigan ilova; mustaqil servis gateway topologiyasi hali mavjud emas.

`backend/app/api/deps.py` OAuth2 Bearer tokenni tekshiradi, token subjectidan user UUID oladi va faol foydalanuvchini DB dan topadi. `require_permission` orqali rolga asoslangan ruxsat tekshiriladi. `backend/app/core/permissions.py` da owner, admin, manager, sales, developer, accountant va client rollari mavjud.

CORS hozir FastAPI ilovasida sozlangan. API docs production muhitida o'chirilgan. Hozirgi kodda alohida gateway, RabbitMQ client, service registry yoki service-to-service authentication ko'rinmadi. Bular implementatsiya qilinmagan deb hisoblanadi; repo bo'yicha to'liq qidiruvsiz yo'qligi haqida mutlaq xulosa qilinmaydi.

## 2. Maqsadli trafik yo'li

```mermaid
flowchart TD
  U[Web / Admin / Client Portal] --> EDGE[HTTPS Reverse Proxy]
  EDGE --> GW[API Gateway]
  GW --> AUTH[Identity Service]
  GW --> CRM[CRM Service]
  GW --> PROJ[Project Service]
  GW --> FIN[Finance Service]
  GW --> DOC[Document Service]
  GW --> NOTIF[Notification Service]
  GW --> DEL[Delivery Service]
  GW --> REP[Reporting Service]
  CRM --> MQ[(RabbitMQ)]
  PROJ --> MQ
  FIN --> MQ
  DOC --> MQ
  NOTIF --> MQ
  DEL --> MQ
  MQ --> REP
```

Reverse proxy tashqi TLS va basic edge protectionni bajaradi. Gateway marshrutlash, request ID, limitlar va tokenni tekshirish siyosatini boshqaradi. Har bir service o'z endpointida authorization va resource ownership tekshiruvini qayta bajaradi. Gateway tekshiruvi backend authorization o'rnini bosmaydi.

## 3. Gateway vazifalari
- `/api/v1/auth/*` -> Identity & Access.
- `/api/v1/crm/*` -> CRM.
- `/api/v1/projects/*` -> Project.
- `/api/v1/finance/*` -> Finance.
- `/api/v1/documents/*` -> Document.
- `/api/v1/notifications/*` -> Notification (faqat internal yoki ruxsatli admin endpointlar).
- `/api/v1/delivery/*` -> Delivery.
- `/api/v1/reports/*` -> Reporting.
- TLS termination, request/correlation ID, access log, timeout, body size limit.
- Per-IP va per-user rate limit; auth endpointlar uchun alohida qat'iy limit.
- Request schema/content-type tekshiruvlari va xavfsiz header forwarding.
- Health/readiness routing va graceful draining.

Gateway biznes qoidalarni o'zida takrorlamaydi; domain validation va ownership tegishli servisda qoladi.

## 4. Authentication va authorization
1. Client Identity servisidan access token oladi.
2. Gateway token imzosi, issuer, audience, expiry va algoritm allowlistni tekshiradi.
3. Token ichidagi subject va minimal scope/role ma'lumotlari olinadi; token ichidagi rol eskirishi mumkinligi hisobga olinadi.
4. Service o'z endpointida permission va resurs ownershipni tekshiradi.
5. Yuqori xavfli Finance/Delivery operatsiyalarida zarur bo'lsa Identity introspection yoki qisqa token TTL/role version siyosati ishlatiladi.

Talablar:
- Asimmetrik imzo (masalan, EdDSA yoki RS256) va JWKS key rotation afzal; algoritmni token headeridan ko'r-ko'rona tanlamaslik.
- Issuer/audience/expiry/nbf tekshirish.
- Access token qisqa muddatli; refresh token faqat Identity servisda, hash ko'rinishida saqlanadi.
- Token va secretlar logga yozilmaydi.
- Internal service auth uchun mTLS yoki qisqa muddatli service credential; public user tokenni ichki credential o'rnida ishlatmaslik.
- Har bir servis RBAC bilan birga tenant/client/project ownershipni tekshiradi.
- Gatewaydan kelgan `X-User-Id`, `X-Role` kabi headerlarga ishonish faqat gateway ularni tashqi so'rovdan tozalab, imzolangan internal context bilan almashtirgan taqdirdagina mumkin. Aks holda headerlar spoof qilinishi mumkin.

## 5. Servislararo aloqa
### Sinxron REST
Quyidagi holatlarda ishlatiladi:
- UI ga darhol javob kerak.
- Joriy holatni authoritative servisdan tekshirish zarur.
- Kichik, qisqa va aniq request/response.

Talablar: timeout, bounded retry faqat idempotent so'rovlar uchun, circuit breaker, correlation ID, trace context, pagination va API version.

### Asinxron event
Quyidagi holatlarda ishlatiladi:
- CRM client yaratildi.
- Project status o'zgardi.
- Finance invoice chiqarildi yoki payment qabul qilindi.
- Document scan tugadi.
- Deployment tugadi yoki xatoga uchradi.

RabbitMQ exchange/topic, durable queue, dead-letter exchange, retry delay va consumer idempotency kerak. Publisher transactional outbox ishlatadi; consumer inbox/event_id orqali takroriy xabarni zararsiz qiladi.

## 6. Event envelope
Har bir event quyidagi umumiy shaklda bo'ladi:

```json
{
  "event_id": "uuid",
  "event_type": "finance.payment.received.v1",
  "schema_version": 1,
  "occurred_at": "2026-12-31T10:00:00Z",
  "producer": "finance-service",
  "correlation_id": "uuid",
  "causation_id": "uuid",
  "payload": {}
}
```

Payloadda zarur minimum ma'lumot bo'ladi. Maxfiy ma'lumot, access token yoki to'liq karta/credential ma'lumoti eventga kiritilmaydi. Event schema backward-compatible tarzda o'zgartiriladi; breaking change yangi version talab qiladi.

## 7. Xatolar va HTTP standartlari
- 400: noto'g'ri so'rov.
- 401: token yo'q/yaroqsiz.
- 403: permission yo'q.
- 404: resurs topilmadi yoki scope tashqarisida (IDOR ma'lumotini oshkor qilmaslik uchun).
- 409: state conflict/idempotency conflict.
- 422: schema/business validation.
- 429: rate limit.
- 502/503/504: upstream xatosi, servis mavjud emas yoki timeout.

Standart error envelope: `code`, `message`, `request_id`, optional `details`. Stack trace yoki secret clientga qaytarilmaydi.

## 8. Rate limit va abuse protection
- Login, token refresh, verification va password reset uchun alohida limit.
- Public lead form uchun IP + normalized contact bo'yicha abuse nazorati.
- Authenticated API uchun user ID + tenant/client scope.
- Gateway rate limit bilan birga domain-level limitlar saqlanadi.
- Redis rate limit store uchun ishlatilishi mumkin; Redis ishlamasa fail-open yoki fail-closed qarori endpoint riskiga qarab belgilanadi. Auth/Finance/Delivery uchun default fail-closed, oddiy public read uchun alohida risk qarori.

## 9. CORS, headers va transport
- CORS faqat kerakli frontend originlariga ruxsat beradi.
- Credentials va wildcard origin birga ishlatilmaydi.
- `Authorization`, `Content-Type`, `Idempotency-Key`, trace/request ID kabi zarur headerlar allowlist qilinadi.
- `X-Forwarded-For` va `X-Forwarded-Proto` faqat ishonchli proxydan qabul qilinadi.
- Internal service portlari public internetga ochilmaydi.
- Gateway request body hajmi, upload yo'li va timeoutni endpoint turiga qarab cheklaydi.

## 10. Observability
Har bir request/event uchun:
- request_id va correlation_id;
- service, route, status code, latency;
- trace_id/span_id;
- upstream service va retry count;
- structured JSON log.

Metriclar: request rate, error rate, latency p50/p95/p99, active requests, queue depth, consumer lag, DLQ count, auth failure, rate limit count. PII va tokenlar logga kiritilmaydi.

## 11. OpenAPI va contract test
- Har bir servis OpenAPI hujjatini chiqaradi.
- API schema CI da lint qilinadi.
- Consumer/provider contract testlar majburiy.
- Gateway route testlari va auth bypass testlari.
- Breaking change aniqlansa API version bump yoki backward-compatible migration.
- Production API docs public ochilmaydi; internal docs auth bilan himoyalanadi.

## 12. Deploy va tarmoq segmentatsiyasi
- Har bir service alohida container va internal networkda.
- Faqat gateway/reverse proxy public portga ega.
- DB va RabbitMQ public internetga ochilmaydi.
- Har bir service uchun alohida DB credential va secret.
- Health endpointlar: liveness va readiness.
- Rolling deploy yoki blue/green faqat server resursi imkon bersa.
- Gateway config va service route o'zgarishlari version control orqali review qilinadi.

## 13. Bosqichma-bosqich joriy etish
1. Hozirgi FastAPI OpenAPI va route baseline snapshot.
2. Request ID, structured log va timeout siyosati.
3. Reverse proxy configni stagingda sinash.
4. Gatewayni avval mavjud monolithga proxy sifatida qo'yish; route parity test.
5. Gateway auth validation va rate limitni test qilish.
6. RabbitMQ + outbox/inbox pilotini Notification yoki CRM eventida sinash.
7. Birinchi mustaqil servisni ajratish va contract test.
8. Gateway routingni yangi servisga o'tkazish; rollback route saqlash.
9. Keyingi servislarni navbat bilan ajratish.
10. Monitoring, load/security test va rollback drill.

## 14. Qabul mezonlari
- Public trafik faqat gateway orqali.
- Token validation va service-side authorization testdan o'tgan.
- Spoof qilingan identity headerlar rad etiladi.
- Rate limit va abuse testlari o'tgan.
- Gateway upstream timeout/retry siyosati sinovdan o'tgan.
- Event duplicate, retry va DLQ testlari o'tgan.
- Contract va E2E testlar muvaffaqiyatli.
- Secret/PII loglarda yo'q.
- Rollback amalda sinovdan o'tgan.

## 15. Ochiq qarorlar
- Gateway implementatsiyasi: Nginx/Traefik edge + FastAPI gateway yoki Kong/Envoy kabi maxsus gateway.
- Token signing algoritmi va Identity provider.
- JWKS rotation va revocation strategiyasi.
- RabbitMQ deployment va monitoring.
- Rate-limit kvotalari.
- Internal mTLS yoki service credential mexanizmi.
- Observability stack va retention.
- Staging/production muhitlari va resurs byudjeti.

## 16. Cheklov
Ushbu hujjat maqsadli dizayn va mavjud backenddan ko'rilgan holatni ajratadi. U API Gateway, RabbitMQ, mustaqil mikroservislar yoki production deploy mavjudligini tasdiqlamaydi. Implementatsiya oldidan to'liq security review, OpenAPI baseline, integration test va server resurslari tekshirilishi shart.
