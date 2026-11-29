"""HTTP routes for Fyyur."""

from datetime import datetime

from flask import (
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload

from forms import ArtistForm, ShowForm, VenueForm
from models import Artist, Show, Venue, db

# Fields the edit templates do not post. They stay as stored on the row.
_VENUE_EDIT_IGNORE = ('genres', 'country', 'twitter_link')
_ARTIST_EDIT_IGNORE = ('country', 'twitter_link', 'instagram_link')


def register_routes(app):
    @app.route('/')
    def index():
        return render_template('pages/home.html')

    @app.route('/venues')
    def venues():
        rows = db.session.scalars(
            db.select(Venue).order_by(
                Venue.city, Venue.state, Venue.country, Venue.name
            )
        ).all()
        grouped = {}
        for venue in rows:
            key = (venue.city, venue.state, venue.country)
            grouped.setdefault(key, []).append(venue)

        areas = [
            {
                'city': city,
                'state': state,
                'country': country,
                'venues': venue_rows,
            }
            for (city, state, country), venue_rows in grouped.items()
        ]
        return render_template('pages/venues.html', areas=areas)

    @app.route('/venues/search', methods=['POST'])
    def search_venues():
        term = request.form.get('search_term', '')
        results = _search(Venue, term)
        return render_template(
            'pages/search_venues.html', results=results, search_term=term
        )

    @app.route('/venues/<int:venue_id>')
    def show_venue(venue_id):
        venue = db.get_or_404(Venue, venue_id)
        shows = db.session.scalars(
            db.select(Show)
            .where(Show.venue_id == venue.id)
            .options(joinedload(Show.artist))
        ).unique().all()
        past, upcoming = _split_shows(shows)

        data = {
            'id': venue.id,
            'name': venue.name,
            'genres': venue.genres or [],
            'address': venue.address,
            'city': venue.city,
            'state': venue.state,
            'country': venue.country,
            'phone': venue.phone,
            'website': venue.website,
            'facebook_link': venue.facebook_link,
            'image_link': venue.image_link,
            'seeking_talent': venue.seeking_talent,
            'seeking_description': venue.seeking_description,
            'past_shows': [_venue_show_card(show) for show in past],
            'upcoming_shows': [_venue_show_card(show) for show in upcoming],
            'past_shows_count': len(past),
            'upcoming_shows_count': len(upcoming),
        }
        return render_template('pages/show_venue.html', venue=data)

    @app.route('/venues/create', methods=['GET', 'POST'])
    def create_venue():
        form = VenueForm()
        if request.method == 'POST':
            messages = _validation_messages(form)
            if messages:
                _flash_all(messages)
                return render_template('forms/new_venue.html', form=form)

            venue = Venue()
            _apply_venue_form(venue, form)
            if _commit_or_flash(
                f'An error occurred. Venue {venue.name} could not be listed.'
            ):
                flash(f'Venue {venue.name} was successfully listed!')
                return redirect(url_for('show_venue', venue_id=venue.id))
        return render_template('forms/new_venue.html', form=form)

    @app.route('/venues/<int:venue_id>/edit', methods=['GET', 'POST'])
    def edit_venue(venue_id):
        venue = db.get_or_404(Venue, venue_id)
        if request.method == 'POST':
            form = VenueForm()
            messages = _validation_messages(form, ignore=_VENUE_EDIT_IGNORE)
            if messages:
                _flash_all(messages)
                return render_template(
                    'forms/edit_venue.html', form=form, venue=venue
                )
            _apply_venue_form(venue, form, only_posted=True)
            if _commit_or_flash(
                f'An error occurred. Venue {venue.name} could not be updated.'
            ):
                flash(f'Venue {venue.name} was successfully updated!')
                return redirect(url_for('show_venue', venue_id=venue.id))
            return render_template(
                'forms/edit_venue.html', form=form, venue=venue
            )

        return render_template(
            'forms/edit_venue.html',
            form=_venue_form_from_model(venue),
            venue=venue,
        )

    @app.route('/venues/<int:venue_id>/delete', methods=['POST', 'DELETE'])
    def delete_venue(venue_id):
        venue = db.get_or_404(Venue, venue_id)
        db.session.delete(venue)
        if _commit_or_flash('An error occurred. Venue could not be deleted.'):
            flash('Venue was successfully deleted!')
        return redirect(url_for('venues'))

    @app.route('/artists')
    def artists():
        rows = db.session.scalars(
            db.select(Artist).order_by(Artist.name)
        ).all()
        return render_template('pages/artists.html', artists=rows)

    @app.route('/artists/search', methods=['POST'])
    def search_artists():
        term = request.form.get('search_term', '')
        results = _search(Artist, term)
        return render_template(
            'pages/search_artists.html', results=results, search_term=term
        )

    @app.route('/artists/<int:artist_id>')
    def show_artist(artist_id):
        artist = db.get_or_404(Artist, artist_id)
        shows = db.session.scalars(
            db.select(Show)
            .where(Show.artist_id == artist.id)
            .options(joinedload(Show.venue))
        ).unique().all()
        past, upcoming = _split_shows(shows)

        data = {
            'id': artist.id,
            'name': artist.name,
            'genres': artist.genres or [],
            'city': artist.city,
            'state': artist.state,
            'country': artist.country,
            'phone': artist.phone,
            'website': artist.website,
            'facebook_link': artist.facebook_link,
            'twitter_link': artist.twitter_link,
            'instagram_link': artist.instagram_link,
            'seeking_venue': artist.seeking_venue,
            'seeking_description': artist.seeking_description,
            'image_link': artist.image_link,
            'past_shows': [_artist_show_card(show) for show in past],
            'upcoming_shows': [_artist_show_card(show) for show in upcoming],
            'past_shows_count': len(past),
            'upcoming_shows_count': len(upcoming),
        }
        return render_template('pages/show_artist.html', artist=data)

    @app.route('/artists/create', methods=['GET', 'POST'])
    def create_artist():
        form = ArtistForm()
        if request.method == 'POST':
            messages = _validation_messages(form)
            if messages:
                _flash_all(messages)
                return render_template('forms/new_artist.html', form=form)

            artist = Artist()
            _apply_artist_form(artist, form)
            if _commit_or_flash(
                f'An error occurred. Artist {artist.name} could not be listed.'
            ):
                flash(f'Artist {artist.name} was successfully listed!')
                return redirect(url_for('show_artist', artist_id=artist.id))
        return render_template('forms/new_artist.html', form=form)

    @app.route('/artists/<int:artist_id>/edit', methods=['GET', 'POST'])
    def edit_artist(artist_id):
        artist = db.get_or_404(Artist, artist_id)
        if request.method == 'POST':
            form = ArtistForm()
            messages = _validation_messages(form, ignore=_ARTIST_EDIT_IGNORE)
            if messages:
                _flash_all(messages)
                return render_template(
                    'forms/edit_artist.html', form=form, artist=artist
                )
            _apply_artist_form(artist, form, only_posted=True)
            if _commit_or_flash(
                'An error occurred. Artist '
                f'{artist.name} could not be updated.'
            ):
                flash(f'Artist {artist.name} was successfully updated!')
                return redirect(url_for('show_artist', artist_id=artist.id))
            return render_template(
                'forms/edit_artist.html', form=form, artist=artist
            )

        return render_template(
            'forms/edit_artist.html',
            form=_artist_form_from_model(artist),
            artist=artist,
        )

    @app.route('/artists/<int:artist_id>/delete', methods=['POST', 'DELETE'])
    def delete_artist(artist_id):
        artist = db.get_or_404(Artist, artist_id)
        db.session.delete(artist)
        if _commit_or_flash('An error occurred. Artist could not be deleted.'):
            flash('Artist was successfully deleted!')
        return redirect(url_for('artists'))

    @app.route('/shows')
    def shows():
        rows = db.session.scalars(
            db.select(Show)
            .options(joinedload(Show.artist), joinedload(Show.venue))
            .order_by(Show.start_time)
        ).unique().all()
        data = [
            {
                'venue_id': show.venue_id,
                'venue_name': show.venue.name,
                'artist_id': show.artist_id,
                'artist_name': show.artist.name,
                'artist_image_link': show.artist.image_link,
                'start_time': show.start_time,
            }
            for show in rows
        ]
        return render_template('pages/shows.html', shows=data)

    @app.route('/shows/create', methods=['GET', 'POST'])
    def create_show():
        form = ShowForm()
        if request.method == 'POST':
            messages = _validation_messages(form)
            if messages:
                _flash_all(messages)
                return render_template('forms/new_show.html', form=form)

            artist = db.session.get(Artist, form.artist_id.data)
            venue = db.session.get(Venue, form.venue_id.data)
            if artist is None or venue is None:
                flash('That artist id or venue id does not exist.')
                return render_template('forms/new_show.html', form=form)

            show = Show(
                artist_id=artist.id,
                venue_id=venue.id,
                start_time=form.start_time.data,
                genres=form.genres.data or None,
            )
            db.session.add(show)
            if _commit_or_flash(
                'An error occurred. Show could not be listed.'
            ):
                flash('Show was successfully listed!')
                return redirect(url_for('shows'))
        return render_template('forms/new_show.html', form=form)

    @app.route(
        '/shows/delete/<int:venue_id>/<int:artist_id>',
        methods=['POST', 'DELETE'],
    )
    def delete_show(venue_id, artist_id):
        rows = db.session.scalars(
            db.select(Show).where(
                Show.venue_id == venue_id,
                Show.artist_id == artist_id,
            )
        ).all()
        if not rows:
            flash('No matching show was found.')
            return redirect(url_for('shows'))

        for show in rows:
            db.session.delete(show)
        if _commit_or_flash(
            'An error occurred. The show could not be cancelled.'
        ):
            flash('The show was successfully cancelled.')
        return redirect(url_for('shows'))


def _search(model, term):
    pattern = _ilike_pattern(term.strip())
    rows = db.session.scalars(
        db.select(model)
        .where(
            db.or_(
                model.name.ilike(pattern, escape='\\'),
                model.city.ilike(pattern, escape='\\'),
                model.state.ilike(pattern, escape='\\'),
            )
        )
        .order_by(model.name)
    ).all()
    return {
        'count': len(rows),
        'data': [{'id': row.id, 'name': row.name} for row in rows],
    }


def _ilike_pattern(term):
    escaped = (
        term.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    )
    return f'%{escaped}%'


def _split_shows(shows):
    now = datetime.now()
    past = sorted(
        (show for show in shows if show.start_time < now),
        key=lambda show: show.start_time,
        reverse=True,
    )
    upcoming = sorted(
        (show for show in shows if show.start_time >= now),
        key=lambda show: show.start_time,
    )
    return past, upcoming


def _venue_show_card(show):
    return {
        'artist_id': show.artist_id,
        'artist_name': show.artist.name,
        'artist_image_link': show.artist.image_link,
        'start_time': show.start_time,
    }


def _artist_show_card(show):
    return {
        'venue_id': show.venue_id,
        'venue_name': show.venue.name,
        'venue_image_link': show.venue.image_link,
        'start_time': show.start_time,
    }


def _validation_messages(form, ignore=()):
    form.validate()
    ignored = set(ignore)
    messages = []
    for name, errors in form.errors.items():
        if name in ignored:
            continue
        field = getattr(form, name, None)
        label = getattr(getattr(field, 'label', None), 'text', None) or name
        messages.extend(f'{label}: {error}' for error in errors)
    return messages


def _flash_all(messages):
    for message in messages:
        flash(message)


def _blank_to_none(value):
    if value is None:
        return None
    if isinstance(value, str) and value.strip() == '':
        return None
    return value


def _posted(name, only_posted):
    return not only_posted or name in request.form


def _apply_venue_form(venue, form, only_posted=False):
    if _posted('name', only_posted):
        venue.name = form.name.data
    if _posted('city', only_posted):
        venue.city = form.city.data
    if _posted('state', only_posted):
        venue.state = form.state.data or ''
    if _posted('country', only_posted):
        venue.country = form.country.data
    if _posted('address', only_posted):
        venue.address = form.address.data
    if _posted('phone', only_posted):
        venue.phone = _blank_to_none(form.phone.data)
    if _posted('image_link', only_posted):
        venue.image_link = _blank_to_none(form.image_link.data)
    if _posted('facebook_link', only_posted):
        venue.facebook_link = _blank_to_none(form.facebook_link.data)
    if _posted('twitter_link', only_posted):
        venue.twitter_link = _blank_to_none(form.twitter_link.data)
    if _posted('genres', only_posted):
        venue.genres = form.genres.data or []
    if _posted('website', only_posted):
        venue.website = _blank_to_none(form.website.data)
    if _posted('seeking_talent', only_posted):
        venue.seeking_talent = form.seeking_talent.data == 'Yes'
    if _posted('seeking_description', only_posted):
        venue.seeking_description = _blank_to_none(
            form.seeking_description.data
        )
    if not only_posted:
        db.session.add(venue)


def _apply_artist_form(artist, form, only_posted=False):
    if _posted('name', only_posted):
        artist.name = form.name.data
    if _posted('city', only_posted):
        artist.city = form.city.data
    if _posted('state', only_posted):
        artist.state = form.state.data or ''
    if _posted('country', only_posted):
        artist.country = form.country.data
    if _posted('phone', only_posted):
        artist.phone = _blank_to_none(form.phone.data)
    if _posted('genres', only_posted):
        artist.genres = form.genres.data or []
    if _posted('image_link', only_posted):
        artist.image_link = _blank_to_none(form.image_link.data)
    if _posted('facebook_link', only_posted):
        artist.facebook_link = _blank_to_none(form.facebook_link.data)
    if _posted('twitter_link', only_posted):
        artist.twitter_link = _blank_to_none(form.twitter_link.data)
    if _posted('instagram_link', only_posted):
        artist.instagram_link = _blank_to_none(form.instagram_link.data)
    if _posted('website', only_posted):
        artist.website = _blank_to_none(form.website.data)
    if _posted('seeking_venue', only_posted):
        artist.seeking_venue = form.seeking_venue.data == 'Yes'
    if _posted('seeking_description', only_posted):
        artist.seeking_description = _blank_to_none(
            form.seeking_description.data
        )
    if not only_posted:
        db.session.add(artist)


def _venue_form_from_model(venue):
    form = VenueForm(obj=venue)
    form.seeking_talent.data = 'Yes' if venue.seeking_talent else 'No'
    form.state.data = venue.state or ''
    form.genres.data = list(venue.genres or [])
    return form


def _artist_form_from_model(artist):
    form = ArtistForm(obj=artist)
    form.seeking_venue.data = 'Yes' if artist.seeking_venue else 'No'
    form.state.data = artist.state or ''
    form.genres.data = list(artist.genres or [])
    return form


def _commit_or_flash(error_message):
    try:
        db.session.commit()
        return True
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(error_message)
        flash(error_message)
        return False
