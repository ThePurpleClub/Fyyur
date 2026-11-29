"""Sample data for a fresh database.

Run `flask --app app seed` or `python seed.py` after migrations. If any venue
already exists, this does nothing.
"""

from datetime import datetime, timedelta

from models import Artist, Show, Venue, db


def seed_data():
    if db.session.scalar(db.select(Venue).limit(1)) is not None:
        print('Venues already exist; not seeding.')
        return

    image = 'https://placehold.co/600x400?text=Fyyur'
    hop = Venue(
        name='The Musical Hop',
        city='San Francisco',
        state='CA',
        country='US',
        address='1015 Folsom Street',
        phone='123-123-1234',
        image_link=image,
        facebook_link='https://www.facebook.com/TheMusicalHop',
        genres=['Jazz', 'Reggae', 'Classical', 'Folk'],
        website='https://www.themusicalhop.com',
        seeking_talent=True,
        seeking_description=(
            'We are on the lookout for a local artist to play every two weeks.'
        ),
    )
    pianos = Venue(
        name='The Dueling Pianos Bar',
        city='New York',
        state='NY',
        country='US',
        address='335 Delancey Street',
        phone='914-003-1132',
        image_link=image,
        facebook_link='https://www.facebook.com/theduelingpianos',
        genres=['Classical', 'R&B', 'Hip-Hop'],
        website='https://www.theduelingpianos.com',
        seeking_talent=False,
    )
    park = Venue(
        name='Park Square Live Music & Coffee',
        city='San Francisco',
        state='CA',
        country='US',
        address='34 Whiskey Moore Ave',
        phone='415-000-1234',
        image_link=image,
        facebook_link='https://www.facebook.com/ParkSquareLiveMusicAndCoffee',
        genres=['Rock n Roll', 'Jazz', 'Classical', 'Folk'],
        website='https://www.parksquarelivemusicandcoffee.com',
        seeking_talent=False,
    )
    budokan = Venue(
        name='Nippon Budokan',
        city='Tokyo',
        state='',
        country='JP',
        address='2-3 Kitanomaru Koen',
        phone='+81 3-3216-5100',
        image_link=image,
        genres=['Rock n Roll', 'J-Pop'],
        website='https://www.nipponbudokan.or.jp',
        seeking_talent=False,
    )

    guns = Artist(
        name='Guns N Petals',
        city='San Francisco',
        state='CA',
        country='US',
        phone='326-123-5000',
        genres=['Rock n Roll'],
        image_link=image,
        facebook_link='https://www.facebook.com/GunsNPetals',
        website='https://www.gunsnpetalsband.com',
        seeking_venue=True,
        seeking_description=(
            'Looking for shows to perform at in the San Francisco Bay Area!'
        ),
    )
    matt = Artist(
        name='Matt Quevedo',
        city='New York',
        state='NY',
        country='US',
        phone='300-400-5000',
        genres=['Jazz'],
        image_link=image,
        facebook_link='https://www.facebook.com/mattquevedo923251523',
        seeking_venue=False,
    )
    sax = Artist(
        name='The Wild Sax Band',
        city='Tokyo',
        state='',
        country='JP',
        phone='+81 90-0000-0000',
        genres=['Jazz', 'Classical'],
        image_link=image,
        seeking_venue=False,
    )

    now = datetime.now().replace(microsecond=0)
    shows = [
        Show(
            venue=hop,
            artist=guns,
            start_time=now + timedelta(days=14),
            genres=['Rock n Roll'],
        ),
        Show(
            venue=park,
            artist=matt,
            start_time=now - timedelta(days=30),
            genres=['Jazz'],
        ),
        Show(
            venue=pianos,
            artist=guns,
            start_time=now + timedelta(days=40),
            genres=['Rock n Roll'],
        ),
        Show(
            venue=budokan,
            artist=sax,
            start_time=now + timedelta(days=7),
            genres=['Jazz'],
        ),
    ]

    db.session.add_all([hop, pianos, park, budokan, guns, matt, sax, *shows])
    db.session.commit()
    print('Seeded sample venues, artists, and shows.')


if __name__ == '__main__':
    from app import app

    with app.app_context():
        seed_data()
