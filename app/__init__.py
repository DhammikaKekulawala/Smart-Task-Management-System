from flask import Flask
from .extensions import db, migrate, jwt, cors

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')

    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}}, supports_credentials=True)


    # Create tables inside the app context ✅
    with app.app_context():
        db.create_all()

    # Register blueprints
    from .api.health import bp as health_bp
    from .api.auth import bp as auth_bp
    from .api.users import bp as users_bp
    from .api.projects import bp as projects_bp
    from .api.tasks import bp as tasks_bp
    from .api.comments import bp as comments_bp
    from .api.dashboard import bp as dashboard_bp
    from .api.notifications import bp as notifications_bp
    from .api.files import bp as files_bp


    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(files_bp)

    return app
