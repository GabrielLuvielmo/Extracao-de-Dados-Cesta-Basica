import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    category = Column(String)
    name = Column(String)
    price = Column(Float)
    quantity_str = Column(String)
    url = Column(String)
    scraped_at = Column(DateTime)

class IPCA(Base):
    __tablename__ = 'ipca'
    id = Column(Integer, primary_key=True)
    date = Column(String)   # YYYY-MM
    value = Column(Float)   # variação %

engine = create_engine('sqlite:///cesta_basica.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

class CestaPipeline:
    def open_spider(self, spider):
        self.session = Session()

    def process_item(self, item, spider):
        product = Product(
            category=item['category'],
            name=item['name'],
            price=item['price'],
            quantity_str=item['quantity_str'],
            url=item['url'],
            scraped_at=datetime.now()
        )
        self.session.add(product)
        self.session.commit()
        return item

    def close_spider(self, spider):
        self.session.close()