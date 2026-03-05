from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

cards = [
    models.GirlCard(name="Neon Nina", rarity="common", drift_bonus=1.1, description="Ночная гонщица"),
    models.GirlCard(name="Cyber Kate", rarity="rare", drift_bonus=1.2, description="Кибер-панк принцесса"),
    models.GirlCard(name="Pixel Paula", rarity="epic", drift_bonus=1.3, description="Пиксельная дива"),
]

if db.query(models.GirlCard).count() == 0:
    db.add_all(cards)
    db.commit()
    print("Карточки добавлены.")
else:
    print("Карточки уже есть.")
db.close()