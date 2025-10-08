from database import db
from datetime import datetime
class Cards(db.Model):
    __tablename__ = 'ads'

    id = db.Column(db.Integer, primary_key = True)
    title = db.Column(db.String(100))
    type = db.Column(db.String(100))
    city = db.Column(db.String(100))
    price = db.Column(db.Numeric(12, 2))
    description = db.Column(db.String(200))
    status = db.Column(db.String(100))
    date = db.Column(db.DateTime, default = datetime.utcnow, onupdate = datetime.utcnow)
    photo_path = db.Column(db.String(255))

    def __repr__(self):
        return f'<Cards {self.title}>'