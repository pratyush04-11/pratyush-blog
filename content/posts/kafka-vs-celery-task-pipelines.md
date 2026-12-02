---
title: "Kafka or Celery? Choosing the Right Backbone for Async Work"
date: 2026-11-20
category: Distributed Systems
summary: "Both move work out of the request path, but they solve different problems. A practical guide to picking one, or using both together."
tags: [kafka, celery, redis, architecture]
---

"Should we use Kafka or Celery?" comes up in almost every backend design discussion. The honest answer is that they're built for different jobs, and many mature systems use both.

## The core difference

**Celery is a task queue.** You send a *command* ("resize this image", "send this email") and one worker executes it. Once a task is acknowledged, it is gone.

**Kafka is a distributed log.** You publish an *event* ("order created"), and any number of independent consumer groups read it at their own pace. Events are retained and can be replayed.

| | Celery (+ Redis/RabbitMQ) | Apache Kafka |
| --- | --- | --- |
| Model | Task / command | Event / fact |
| Consumers per message | One | Many (one per group) |
| Retention | Until acknowledged | Time- or size-based, replayable |
| Ordering | Not guaranteed | Per partition |
| Retries and scheduling | Built in | You build it |
| Operational weight | Light | Heavier |

## When Celery fits

- Background jobs triggered by an API call
- Retries with backoff, ETA and countdown scheduling, periodic tasks (beat)
- A small number of task types owned by one service

```python
@celery_app.task(
    bind=True,
    autoretry_for=(httpx.HTTPError,),
    retry_backoff=True,
    max_retries=5,
)
def sync_customer(self, customer_id: int) -> None:
    customer = repo.get(customer_id)
    crm_client.upsert(customer)
```

Make tasks **idempotent**. With retries and at-least-once delivery, the same task *will* run twice eventually.

## When Kafka fits

- Several services need to react to the same thing
- You need an audit trail or the ability to replay history
- High throughput with ordering per key (e.g. per account)

```python
producer.send(
    "orders.created",
    key=str(order.account_id).encode(),   # same key -> same partition -> ordered
    value=order.model_dump_json().encode(),
)
```

On the consumer side, commit offsets **after** processing, and make handlers idempotent, for example with an upsert keyed on the event ID.

## Using both together

A common pattern: Kafka carries domain events between services, and inside a service a consumer turns relevant events into Celery tasks for retryable, side-effectful work.

```text
API ──► Kafka "orders.created" ──► Billing consumer ──► Celery: charge_card
                               └─► Notification consumer ──► Celery: send_email
```

Each service owns its retries and scheduling while sharing a single source of truth for what happened.

## Rules of thumb

1. A **command** for one worker → Celery.
2. A **fact** other services care about → Kafka.
3. Need both fan-out *and* per-step retries → Kafka between services, Celery within them.
4. Whatever you choose: idempotent handlers, explicit timeouts and a dead-letter path.
