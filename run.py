"""Run script for ShopPilot Management."""

import os
from app import create_app

# Create app with production config or development
config_name = os.environ.get('FLASK_ENV', 'development')
app = create_app(config_name)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = config_name == 'development'
    app.run(host='127.0.0.1', port=port, debug=debug)