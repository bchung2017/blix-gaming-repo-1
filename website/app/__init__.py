import json

from flask import Flask

from .config import Config


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    from .site.routes import bp
    app.register_blueprint(bp)

    @app.context_processor
    def globals_():
        return {"contact_email": Config.CONTACT_EMAIL}

    @app.cli.command("messages")
    def dump_messages():
        """Print contact-form messages as JSON lines."""
        from .stores import get_store
        for m in get_store().all_messages():
            print(json.dumps(m))

    return app
