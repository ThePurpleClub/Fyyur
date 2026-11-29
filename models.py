"""Venue, artist, and show models.

A show belongs to one venue and one artist. Venues and artists each have many
shows.
"""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import false
from sqlalchemy.dialects.postgresql import ARRAY

db = SQLAlchemy()


class Venue(db.Model):
    __tablename__ = 'venues'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(), nullable=False)
    city = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(120), nullable=False, default='')
    country = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(500))
    twitter_link = db.Column(db.String(500))
    genres = db.Column(ARRAY(db.String()), nullable=False, default=list)
    website = db.Column(db.String(500))
    seeking_talent = db.Column(
        db.Boolean, nullable=False, default=False, server_default=false()
    )
    seeking_description = db.Column(db.Text)

    shows = db.relationship(
        'Show',
        back_populates='venue',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )

    def __repr__(self):
        return f'<Venue {self.id} {self.name}>'


class Artist(db.Model):
    __tablename__ = 'artists'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(), nullable=False)
    city = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(120), nullable=False, default='')
    country = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(120))
    genres = db.Column(ARRAY(db.String(120)), nullable=False, default=list)
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(500))
    twitter_link = db.Column(db.String(500))
    website = db.Column(db.String(500))
    seeking_venue = db.Column(
        db.Boolean, nullable=False, default=False, server_default=false()
    )
    seeking_description = db.Column(db.Text)
    instagram_link = db.Column(db.String(500))

    shows = db.relationship(
        'Show',
        back_populates='artist',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )

    def __repr__(self):
        return f'<Artist {self.id} {self.name}>'


class Show(db.Model):
    """A performance by an artist at a venue."""

    __tablename__ = 'shows'

    id = db.Column(db.Integer, primary_key=True)
    start_time = db.Column(db.DateTime, nullable=False)
    venue_id = db.Column(
        db.Integer,
        db.ForeignKey('venues.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    artist_id = db.Column(
        db.Integer,
        db.ForeignKey('artists.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    genres = db.Column(ARRAY(db.String()))

    venue = db.relationship('Venue', back_populates='shows')
    artist = db.relationship('Artist', back_populates='shows')

    def __repr__(self):
        return (
            f'<Show {self.id} venue={self.venue_id} '
            f'artist={self.artist_id} at {self.start_time}>'
        )
