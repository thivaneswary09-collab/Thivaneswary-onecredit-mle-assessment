import asyncio
import json
import aio_pika

from company_recommender.database import get_connection
from company_recommender.embeddings import create_embedding

RABBITMQ_URL = "amqp://guest:guest@localhost:5672/"
QUEUE_NAME = "company-events"


def process_event(event):
    if event.get("type") != "company-upserted":
        return

    registration_number = event.get("registrationNumber")
    updated_at = event.get("updatedAt")
    data = event.get("data", {})

    company_name = data.get("companyName", "Unknown")
    description = data.get("natureOfBusiness")
    state = data.get("state")
    industry = data.get("industry")

    if not registration_number or not updated_at:
        raise ValueError("Missing registration number or timestamp")

    embedding = create_embedding(description or company_name)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO companies (
                    registration_number,
                    company_name,
                    nature_of_business,
                    state,
                    industry,
                    updated_at,
                    embedding
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (registration_number)
                DO UPDATE SET
                    company_name = EXCLUDED.company_name,
                    nature_of_business = EXCLUDED.nature_of_business,
                    state = EXCLUDED.state,
                    industry = EXCLUDED.industry,
                    updated_at = EXCLUDED.updated_at,
                    embedding = EXCLUDED.embedding
                WHERE companies.updated_at < EXCLUDED.updated_at
            """, (
                registration_number,
                company_name,
                description,
                state,
                industry,
                updated_at,
                embedding,
            ))
        conn.commit()


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()

    await channel.set_qos(prefetch_count=10)

    queue = await channel.declare_queue(
        QUEUE_NAME,
        durable=True
    )

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process(requeue=True):
                event = json.loads(message.body.decode())
                process_event(event)
                print("Processed:", event.get("registrationNumber"))


if __name__ == "__main__":
    asyncio.run(main())
