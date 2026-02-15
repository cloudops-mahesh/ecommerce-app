import json

services = {
    "services/product-service/package.json": {
        "name": "product-service",
        "version": "1.0.0",
        "main": "src/index.js",
        "scripts": {
            "start": "node src/index.js",
            "dev": "nodemon src/index.js"
        },
        "dependencies": {
            "cors": "^2.8.5",
            "express": "^4.18.2",
            "express-validator": "^7.0.1",
            "helmet": "^7.0.0",
            "jsonwebtoken": "^9.0.2",
            "pg": "^8.11.3",
            "redis": "^4.6.10"
        },
        "devDependencies": {
            "nodemon": "^3.0.1"
        }
    },
    "services/cart-service/package.json": {
        "name": "cart-service",
        "version": "1.0.0",
        "main": "src/index.js",
        "scripts": {
            "start": "node src/index.js",
            "dev": "nodemon src/index.js"
        },
        "dependencies": {
            "cors": "^2.8.5",
            "express": "^4.18.2",
            "helmet": "^7.0.0",
            "jsonwebtoken": "^9.0.2",
            "redis": "^4.6.10"
        },
        "devDependencies": {
            "nodemon": "^3.0.1"
        }
    },
    "services/order-service/package.json": {
        "name": "order-service",
        "version": "1.0.0",
        "main": "src/index.js",
        "scripts": {
            "start": "node src/index.js",
            "dev": "nodemon src/index.js"
        },
        "dependencies": {
            "cors": "^2.8.5",
            "express": "^4.18.2",
            "helmet": "^7.0.0",
            "jsonwebtoken": "^9.0.2",
            "pg": "^8.11.3",
            "redis": "^4.6.10"
        },
        "devDependencies": {
            "nodemon": "^3.0.1"
        }
    }
}

for filepath, content in services.items():
    with open(filepath, "w") as f:
        json.dump(content, f, indent=2)
    print(f"Fixed: {filepath}")

