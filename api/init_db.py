import os
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATABASE_URL = make_url(os.environ["DATABASE_URL"])
if DATABASE_URL.drivername == "postgresql":
    DATABASE_URL = DATABASE_URL.set(drivername="postgresql+psycopg2")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Campaign(Base):
    __tablename__ = "campaigns"

    campaign_id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    market = Column(String, nullable=False)
    currency = Column(String, nullable=False, default="EUR")
    sales_amount = Column(Float, nullable=False)
    gm1_amount = Column(Float, nullable=False)
    mktg_cost = Column(Float, nullable=False)
    orders_count = Column(Integer, nullable=False)
    clicks_count = Column(Integer, nullable=False)


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    market = Column(String, nullable=False)
    orders = relationship("Order", back_populates="customer")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    campaign_id = Column(String, ForeignKey("campaigns.campaign_id"), nullable=True)
    product_name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, nullable=False)  # zrealizowane, wysłane, anulowane
    sale_date = Column(Date, nullable=False)
    customer = relationship("Customer", back_populates="orders")


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Campaign).count() == 0:
            campaigns = [
                Campaign(
                    campaign_id="CAMP_01", name="Black Friday PL", market="PL", currency="EUR",
                    sales_amount=48500.0, gm1_amount=19200.0, mktg_cost=8000.0,
                    orders_count=640, clicks_count=12800,
                ),
                Campaign(
                    campaign_id="CAMP_02", name="Spring Promo DE", market="DE", currency="EUR",
                    sales_amount=31000.0, gm1_amount=11400.0, mktg_cost=6200.0,
                    orders_count=410, clicks_count=9500,
                ),
                Campaign(
                    campaign_id="CAMP_03", name="Summer Flash PL", market="PL", currency="EUR",
                    sales_amount=19800.0, gm1_amount=6900.0, mktg_cost=3100.0,
                    orders_count=250, clicks_count=6200,
                ),
            ]
            db.add_all(campaigns)
            db.flush()

        if db.query(Customer).count() == 0:
            c1 = Customer(name="Anna Kowalska", email="anna@example.com", market="PL")
            c2 = Customer(name="Hans Weber", email="hans@example.de", market="DE")
            c3 = Customer(name="Marek Nowak", email="marek@example.com", market="PL")
            db.add_all([c1, c2, c3])
            db.flush()

            orders = [
                Order(customer_id=c1.id, campaign_id="CAMP_01", product_name="Laptop Pro 15", amount=1500.0, status="zrealizowane", sale_date=date(2026, 11, 20)),
                Order(customer_id=c1.id, campaign_id="CAMP_01", product_name="Mysz bezprzewodowa", amount=80.0, status="wysłane", sale_date=date(2026, 11, 25)),
                Order(customer_id=c2.id, campaign_id="CAMP_02", product_name="Monitor 27 4K", amount=450.0, status="zrealizowane", sale_date=date(2026, 11, 28)),
                Order(customer_id=c3.id, campaign_id="CAMP_03", product_name="Klawiatura mechaniczna", amount=120.0, status="anulowane", sale_date=date(2026, 12, 2)),
            ]
            db.add_all(orders)

        db.commit()
        print("[DB] Baza db_marek121 zainicjalizowana pomyślnie.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()