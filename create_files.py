
import os

files = {}

files['docker-compose.yml'] = '''version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: ecommerce-postgres
    environment:
      POSTGRES_USER: ecommerce_user
      POSTGRES_PASSWORD: ecommerce_pass
      POSTGRES_DB: ecommerce_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./docker/init.sql:/docker-entrypoint-initdb.d/init.sql
    networks:
      - ecommerce-network

  redis:
    image: redis:7-alpine
    container_name: ecommerce-redis
    ports:
      - "6379:6379"
    networks:
      - ecommerce-network

  user-service:
    build:
      context: ./services/user-service
      dockerfile: Dockerfile
    container_name: user-service
    environment:
      - PORT=3001
      - DB_HOST=postgres
      - DB_USER=ecommerce_user
      - DB_PASS=ecommerce_pass
      - DB_NAME=ecommerce_db
      - REDIS_HOST=redis
      - JWT_SECRET=supersecretjwtkey123456789
    ports:
      - "3001:3001"
    depends_on:
      - postgres
      - redis
    networks:
      - ecommerce-network
    restart: unless-stopped

  product-service:
    build:
      context: ./services/product-service
      dockerfile: Dockerfile
    container_name: product-service
    environment:
      - PORT=3002
      - DB_HOST=postgres
      - DB_USER=ecommerce_user
      - DB_PASS=ecommerce_pass
      - DB_NAME=ecommerce_db
      - REDIS_HOST=redis
    ports:
      - "3002:3002"
    depends_on:
      - postgres
      - redis
    networks:
      - ecommerce-network
    restart: unless-stopped

  cart-service:
    build:
      context: ./services/cart-service
      dockerfile: Dockerfile
    container_name: cart-service
    environment:
      - PORT=3003
      - REDIS_HOST=redis
      - JWT_SECRET=supersecretjwtkey123456789
    ports:
      - "3003:3003"
    depends_on:
      - redis
    networks:
      - ecommerce-network
    restart: unless-stopped

  order-service:
    build:
      context: ./services/order-service
      dockerfile: Dockerfile
    container_name: order-service
    environment:
      - PORT=3004
      - DB_HOST=postgres
      - DB_USER=ecommerce_user
      - DB_PASS=ecommerce_pass
      - DB_NAME=ecommerce_db
      - REDIS_HOST=redis
      - JWT_SECRET=supersecretjwtkey123456789
    ports:
      - "3004:3004"
    depends_on:
      - postgres
      - redis
    networks:
      - ecommerce-network
    restart: unless-stopped

  api-gateway:
    build:
      context: ./services/api-gateway
      dockerfile: Dockerfile
    container_name: api-gateway
    environment:
      - PORT=3000
      - USER_SERVICE_URL=http://user-service:3001
      - PRODUCT_SERVICE_URL=http://product-service:3002
      - CART_SERVICE_URL=http://cart-service:3003
      - ORDER_SERVICE_URL=http://order-service:3004
      - JWT_SECRET=supersecretjwtkey123456789
    ports:
      - "3000:3000"
    depends_on:
      - user-service
      - product-service
      - cart-service
      - order-service
    networks:
      - ecommerce-network
    restart: unless-stopped

networks:
  ecommerce-network:
    driver: bridge

volumes:
  postgres_data:
'''

files['docker/init.sql'] = '''CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    stock INTEGER DEFAULT 0,
    category VARCHAR(100),
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    shipping_address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO products (name, description, price, stock, category) VALUES
('iPhone 15', 'Latest Apple iPhone', 999.99, 50, 'Electronics'),
('Samsung TV 55', '4K Smart TV', 799.99, 30, 'Electronics'),
('Nike Air Max', 'Premium running shoes', 129.99, 100, 'Footwear'),
('Coffee Maker', 'Automatic drip coffee maker', 49.99, 75, 'Kitchen'),
('Laptop Stand', 'Adjustable aluminum stand', 39.99, 150, 'Accessories');
'''

files['services/user-service/package.json'] = '''{
  "name": "user-service",
  "version": "1.0.0",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "dev": "nodemon src/index.js"
  },
  "dependencies": {
    "bcryptjs": "^2.4.3",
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
}
'''

files['services/user-service/Dockerfile'] = '''FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
EXPOSE 3001
CMD ["node", "src/index.js"]
'''

files['services/user-service/src/config/database.js'] = '''const { Pool } = require('pg');

const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'ecommerce_user',
  password: process.env.DB_PASS || 'ecommerce_pass',
  database: process.env.DB_NAME || 'ecommerce_db',
  port: 5432,
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
});

pool.on('error', (err) => {
  console.error('Database error:', err);
});

module.exports = pool;
'''

files['services/user-service/src/config/redis.js'] = '''const redis = require('redis');

const client = redis.createClient({
  socket: {
    host: process.env.REDIS_HOST || 'localhost',
    port: 6379,
  }
});

client.on('error', (err) => console.error('Redis error:', err));
client.on('connect', () => console.log('Redis connected'));

(async () => {
  await client.connect();
})();

module.exports = client;
'''

files['services/user-service/src/middleware/auth.middleware.js'] = '''const jwt = require('jsonwebtoken');

const authMiddleware = (req, res, next) => {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return res.status(401).json({
        success: false,
        message: 'No token provided. Access denied.'
      });
    }
    const token = authHeader.split(' ')[1];
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = decoded;
    next();
  } catch (error) {
    return res.status(401).json({
      success: false,
      message: 'Invalid or expired token'
    });
  }
};

module.exports = authMiddleware;
'''

files['services/user-service/src/models/user.model.js'] = '''const pool = require('../config/database');
const bcrypt = require('bcryptjs');

class UserModel {
  async create(name, email, password) {
    const hashedPassword = await bcrypt.hash(password, 12);
    const query = `
      INSERT INTO users (name, email, password)
      VALUES ($1, $2, $3)
      RETURNING id, name, email, role, created_at
    `;
    const result = await pool.query(query, [name, email, hashedPassword]);
    return result.rows[0];
  }

  async findByEmail(email) {
    const result = await pool.query('SELECT * FROM users WHERE email = $1', [email]);
    return result.rows[0];
  }

  async findById(id) {
    const result = await pool.query(
      'SELECT id, name, email, role, created_at FROM users WHERE id = $1', [id]
    );
    return result.rows[0];
  }

  async verifyPassword(plainPassword, hashedPassword) {
    return bcrypt.compare(plainPassword, hashedPassword);
  }
}

module.exports = new UserModel();
'''

files['services/user-service/src/controllers/user.controller.js'] = '''const jwt = require('jsonwebtoken');
const UserModel = require('../models/user.model');
const redisClient = require('../config/redis');

class UserController {
  async register(req, res) {
    try {
      const { name, email, password } = req.body;
      const existingUser = await UserModel.findByEmail(email);
      if (existingUser) {
        return res.status(409).json({ success: false, message: 'Email already exists' });
      }
      const user = await UserModel.create(name, email, password);
      const token = jwt.sign(
        { id: user.id, email: user.email, role: user.role },
        process.env.JWT_SECRET,
        { expiresIn: '24h' }
      );
      res.status(201).json({ success: true, message: 'Registered successfully', data: { user, token } });
    } catch (error) {
      console.error('Register error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async login(req, res) {
    try {
      const { email, password } = req.body;
      const user = await UserModel.findByEmail(email);
      if (!user) {
        return res.status(401).json({ success: false, message: 'Invalid email or password' });
      }
      const isValid = await UserModel.verifyPassword(password, user.password);
      if (!isValid) {
        return res.status(401).json({ success: false, message: 'Invalid email or password' });
      }
      const token = jwt.sign(
        { id: user.id, email: user.email, role: user.role },
        process.env.JWT_SECRET,
        { expiresIn: '24h' }
      );
      await redisClient.setEx(`session:${user.id}`, 86400, JSON.stringify({ id: user.id, email: user.email }));
      res.json({ success: true, message: 'Login successful', data: { user: { id: user.id, name: user.name, email: user.email }, token } });
    } catch (error) {
      console.error('Login error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getProfile(req, res) {
    try {
      const user = await UserModel.findById(req.user.id);
      if (!user) return res.status(404).json({ success: false, message: 'User not found' });
      res.json({ success: true, data: { user } });
    } catch (error) {
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async logout(req, res) {
    try {
      await redisClient.del(`session:${req.user.id}`);
      res.json({ success: true, message: 'Logged out successfully' });
    } catch (error) {
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new UserController();
'''

files['services/user-service/src/routes/user.routes.js'] = '''const express = require('express');
const router = express.Router();
const UserController = require('../controllers/user.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.post('/register', UserController.register.bind(UserController));
router.post('/login', UserController.login.bind(UserController));
router.get('/profile', authMiddleware, UserController.getProfile.bind(UserController));
router.post('/logout', authMiddleware, UserController.logout.bind(UserController));

module.exports = router;
'''

files['services/user-service/src/index.js'] = '''const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const userRoutes = require('./routes/user.routes');

const app = express();
const PORT = process.env.PORT || 3001;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'user-service', timestamp: new Date().toISOString() });
});

app.use('/api/users', userRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ success: false, message: 'Something went wrong!' });
});

app.listen(PORT, () => console.log(`User Service running on port ${PORT}`));
module.exports = app;
'''

files['services/product-service/package.json'] = '''{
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
    "pg": "^8.11.3",
    "redis": "^4.6.10"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''

files['services/product-service/Dockerfile'] = '''FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
EXPOSE 3002
CMD ["node", "src/index.js"]
'''

files['services/product-service/src/config/database.js'] = files['services/user-service/src/config/database.js']
files['services/product-service/src/config/redis.js'] = files['services/user-service/src/config/redis.js']
files['services/product-service/src/middleware/auth.middleware.js'] = files['services/user-service/src/middleware/auth.middleware.js']

files['services/product-service/src/models/product.model.js'] = '''const pool = require('../config/database');

class ProductModel {
  async findAll(filters = {}) {
    let query = 'SELECT * FROM products WHERE 1=1';
    const params = [];
    let paramCount = 1;

    if (filters.category) {
      query += ` AND category = $${paramCount}`;
      params.push(filters.category);
      paramCount++;
    }

    if (filters.search) {
      query += ` AND (name ILIKE $${paramCount} OR description ILIKE $${paramCount})`;
      params.push(`%${filters.search}%`);
      paramCount++;
    }

    if (filters.minPrice) {
      query += ` AND price >= $${paramCount}`;
      params.push(filters.minPrice);
      paramCount++;
    }

    if (filters.maxPrice) {
      query += ` AND price <= $${paramCount}`;
      params.push(filters.maxPrice);
      paramCount++;
    }

    query += ' ORDER BY created_at DESC';
    const limit = filters.limit || 10;
    const offset = ((filters.page || 1) - 1) * limit;
    query += ` LIMIT $${paramCount} OFFSET $${paramCount + 1}`;
    params.push(limit, offset);

    const result = await pool.query(query, params);
    return result.rows;
  }

  async findById(id) {
    const result = await pool.query('SELECT * FROM products WHERE id = $1', [id]);
    return result.rows[0];
  }

  async create(productData) {
    const { name, description, price, stock, category, image_url } = productData;
    const query = `
      INSERT INTO products (name, description, price, stock, category, image_url)
      VALUES ($1, $2, $3, $4, $5, $6)
      RETURNING *
    `;
    const result = await pool.query(query, [name, description, price, stock, category, image_url]);
    return result.rows[0];
  }

  async getCategories() {
    const result = await pool.query('SELECT DISTINCT category FROM products ORDER BY category');
    return result.rows.map(r => r.category);
  }
}

module.exports = new ProductModel();
'''

files['services/product-service/src/controllers/product.controller.js'] = '''const ProductModel = require('../models/product.model');
const redisClient = require('../config/redis');

class ProductController {
  async getAllProducts(req, res) {
    try {
      const filters = {
        category: req.query.category,
        search: req.query.search,
        minPrice: req.query.minPrice,
        maxPrice: req.query.maxPrice,
        page: req.query.page || 1,
        limit: req.query.limit || 10
      };

      const cacheKey = `products:${JSON.stringify(filters)}`;
      const cached = await redisClient.get(cacheKey);
      if (cached) {
        return res.json({ success: true, source: 'cache', data: JSON.parse(cached) });
      }

      const products = await ProductModel.findAll(filters);
      await redisClient.setEx(cacheKey, 300, JSON.stringify(products));
      res.json({ success: true, source: 'database', data: products });
    } catch (error) {
      console.error('Get products error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getProductById(req, res) {
    try {
      const { id } = req.params;
      const cacheKey = `product:${id}`;
      const cached = await redisClient.get(cacheKey);
      if (cached) {
        return res.json({ success: true, source: 'cache', data: JSON.parse(cached) });
      }

      const product = await ProductModel.findById(id);
      if (!product) {
        return res.status(404).json({ success: false, message: 'Product not found' });
      }

      await redisClient.setEx(cacheKey, 600, JSON.stringify(product));
      res.json({ success: true, source: 'database', data: product });
    } catch (error) {
      console.error('Get product error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async createProduct(req, res) {
    try {
      const product = await ProductModel.create(req.body);
      const keys = await redisClient.keys('products:*');
      if (keys.length > 0) await redisClient.del(keys);
      res.status(201).json({ success: true, message: 'Product created', data: product });
    } catch (error) {
      console.error('Create product error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getCategories(req, res) {
    try {
      const categories = await ProductModel.getCategories();
      res.json({ success: true, data: categories });
    } catch (error) {
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new ProductController();
'''

files['services/product-service/src/routes/product.routes.js'] = '''const express = require('express');
const router = express.Router();
const ProductController = require('../controllers/product.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.get('/', ProductController.getAllProducts.bind(ProductController));
router.get('/categories', ProductController.getCategories.bind(ProductController));
router.get('/:id', ProductController.getProductById.bind(ProductController));
router.post('/', authMiddleware, ProductController.createProduct.bind(ProductController));

module.exports = router;
'''

files['services/product-service/src/index.js'] = '''const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const productRoutes = require('./routes/product.routes');

const app = express();
const PORT = process.env.PORT || 3002;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'product-service', timestamp: new Date().toISOString() });
});

app.use('/api/products', productRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => console.log(`Product Service running on port ${PORT}`));
module.exports = app;
'''

files['services/cart-service/package.json'] = '''{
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
}
'''

files['services/cart-service/Dockerfile'] = '''FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
EXPOSE 3003
CMD ["node", "src/index.js"]
'''

files['services/cart-service/src/config/redis.js'] = files['services/user-service/src/config/redis.js']
files['services/cart-service/src/middleware/auth.middleware.js'] = files['services/user-service/src/middleware/auth.middleware.js']

files['services/cart-service/src/controllers/cart.controller.js'] = '''const redisClient = require('../config/redis');

class CartController {
  async getCart(req, res) {
    try {
      const cartData = await redisClient.get(`cart:${req.user.id}`);
      const cart = cartData ? JSON.parse(cartData) : { items: [], total: 0 };
      res.json({ success: true, data: cart });
    } catch (error) {
      console.error('Get cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async addToCart(req, res) {
    try {
      const { productId, name, price, quantity = 1 } = req.body;
      const cartKey = `cart:${req.user.id}`;
      const cartData = await redisClient.get(cartKey);
      const cart = cartData ? JSON.parse(cartData) : { items: [], total: 0 };

      const existingItem = cart.items.find(item => item.productId === productId);
      if (existingItem) {
        existingItem.quantity += quantity;
        existingItem.subtotal = existingItem.price * existingItem.quantity;
      } else {
        cart.items.push({ productId, name, price, quantity, subtotal: price * quantity });
      }

      cart.total = cart.items.reduce((sum, item) => sum + item.subtotal, 0);
      cart.updatedAt = new Date().toISOString();
      await redisClient.setEx(cartKey, 604800, JSON.stringify(cart));
      res.json({ success: true, message: 'Item added to cart', data: cart });
    } catch (error) {
      console.error('Add to cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async removeFromCart(req, res) {
    try {
      const cartKey = `cart:${req.user.id}`;
      const cartData = await redisClient.get(cartKey);
      if (!cartData) return res.status(404).json({ success: false, message: 'Cart not found' });

      const cart = JSON.parse(cartData);
      cart.items = cart.items.filter(item => item.productId !== parseInt(req.params.productId));
      cart.total = cart.items.reduce((sum, item) => sum + item.subtotal, 0);
      cart.updatedAt = new Date().toISOString();
      await redisClient.setEx(cartKey, 604800, JSON.stringify(cart));
      res.json({ success: true, message: 'Item removed', data: cart });
    } catch (error) {
      console.error('Remove from cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async clearCart(req, res) {
    try {
      await redisClient.del(`cart:${req.user.id}`);
      res.json({ success: true, message: 'Cart cleared', data: { items: [], total: 0 } });
    } catch (error) {
      console.error('Clear cart error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new CartController();
'''

files['services/cart-service/src/routes/cart.routes.js'] = '''const express = require('express');
const router = express.Router();
const CartController = require('../controllers/cart.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.use(authMiddleware);
router.get('/', CartController.getCart.bind(CartController));
router.post('/add', CartController.addToCart.bind(CartController));
router.delete('/remove/:productId', CartController.removeFromCart.bind(CartController));
router.delete('/clear', CartController.clearCart.bind(CartController));

module.exports = router;
'''

files['services/cart-service/src/index.js'] = '''const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const cartRoutes = require('./routes/cart.routes');

const app = express();
const PORT = process.env.PORT || 3003;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'cart-service', timestamp: new Date().toISOString() });
});

app.use('/api/cart', cartRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => console.log(`Cart Service running on port ${PORT}`));
module.exports = app;
'''

files['services/order-service/package.json'] = '''{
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
'''

files['services/order-service/Dockerfile'] = '''FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
EXPOSE 3004
CMD ["node", "src/index.js"]
'''

files['services/order-service/src/config/database.js'] = files['services/user-service/src/config/database.js']
files['services/order-service/src/config/redis.js'] = files['services/user-service/src/config/redis.js']
files['services/order-service/src/middleware/auth.middleware.js'] = files['services/user-service/src/middleware/auth.middleware.js']

files['services/order-service/src/models/order.model.js'] = '''const pool = require('../config/database');

class OrderModel {
  async create(userId, items, totalAmount, shippingAddress) {
    const client = await pool.connect();
    try {
      await client.query('BEGIN');
      const orderResult = await client.query(
        `INSERT INTO orders (user_id, total_amount, shipping_address)
         VALUES ($1, $2, $3) RETURNING *`,
        [userId, totalAmount, shippingAddress]
      );
      const order = orderResult.rows[0];
      for (const item of items) {
        await client.query(
          `INSERT INTO order_items (order_id, product_id, quantity, price)
           VALUES ($1, $2, $3, $4)`,
          [order.id, item.productId, item.quantity, item.price]
        );
      }
      await client.query('COMMIT');
      return order;
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async findByUserId(userId) {
    const query = `
      SELECT o.*,
        json_agg(json_build_object(
          'productId', oi.product_id,
          'quantity', oi.quantity,
          'price', oi.price
        )) as items
      FROM orders o
      LEFT JOIN order_items oi ON o.id = oi.order_id
      WHERE o.user_id = $1
      GROUP BY o.id
      ORDER BY o.created_at DESC
    `;
    const result = await pool.query(query, [userId]);
    return result.rows;
  }

  async findById(id) {
    const query = `
      SELECT o.*,
        json_agg(json_build_object(
          'productId', oi.product_id,
          'quantity', oi.quantity,
          'price', oi.price
        )) as items
      FROM orders o
      LEFT JOIN order_items oi ON o.id = oi.order_id
      WHERE o.id = $1
      GROUP BY o.id
    `;
    const result = await pool.query(query, [id]);
    return result.rows[0];
  }
}

module.exports = new OrderModel();
'''

files['services/order-service/src/controllers/order.controller.js'] = '''const OrderModel = require('../models/order.model');

class OrderController {
  async createOrder(req, res) {
    try {
      const { items, shippingAddress } = req.body;
      if (!items || items.length === 0) {
        return res.status(400).json({ success: false, message: 'Order must have at least one item' });
      }
      const totalAmount = items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
      const order = await OrderModel.create(req.user.id, items, totalAmount, shippingAddress);
      res.status(201).json({ success: true, message: 'Order placed successfully', data: order });
    } catch (error) {
      console.error('Create order error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getUserOrders(req, res) {
    try {
      const orders = await OrderModel.findByUserId(req.user.id);
      res.json({ success: true, data: orders });
    } catch (error) {
      console.error('Get orders error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }

  async getOrderById(req, res) {
    try {
      const order = await OrderModel.findById(req.params.id);
      if (!order) return res.status(404).json({ success: false, message: 'Order not found' });
      res.json({ success: true, data: order });
    } catch (error) {
      console.error('Get order error:', error);
      res.status(500).json({ success: false, message: 'Internal server error' });
    }
  }
}

module.exports = new OrderController();
'''

files['services/order-service/src/routes/order.routes.js'] = '''const express = require('express');
const router = express.Router();
const OrderController = require('../controllers/order.controller');
const authMiddleware = require('../middleware/auth.middleware');

router.use(authMiddleware);
router.post('/', OrderController.createOrder.bind(OrderController));
router.get('/', OrderController.getUserOrders.bind(OrderController));
router.get('/:id', OrderController.getOrderById.bind(OrderController));

module.exports = router;
'''

files['services/order-service/src/index.js'] = '''const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const orderRoutes = require('./routes/order.routes');

const app = express();
const PORT = process.env.PORT || 3004;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'order-service', timestamp: new Date().toISOString() });
});

app.use('/api/orders', orderRoutes);

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => console.log(`Order Service running on port ${PORT}`));
module.exports = app;
'''

files['services/api-gateway/package.json'] = '''{
  "name": "api-gateway",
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
    "http-proxy-middleware": "^2.0.6",
    "jsonwebtoken": "^9.0.2",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''

files['services/api-gateway/Dockerfile'] = '''FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --production
COPY . .
EXPOSE 3000
CMD ["node", "src/index.js"]
'''

files['services/api-gateway/src/index.js'] = '''const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');

const app = express();
const PORT = process.env.PORT || 3000;

const USER_SERVICE = process.env.USER_SERVICE_URL || 'http://localhost:3001';
const PRODUCT_SERVICE = process.env.PRODUCT_SERVICE_URL || 'http://localhost:3002';
const CART_SERVICE = process.env.CART_SERVICE_URL || 'http://localhost:3003';
const ORDER_SERVICE = process.env.ORDER_SERVICE_URL || 'http://localhost:3004';

app.use(helmet());
app.use(cors());
app.use(morgan('combined'));

app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    service: 'api-gateway',
    timestamp: new Date().toISOString()
  });
});

app.use('/api/users', createProxyMiddleware({
  target: USER_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'User service unavailable' }) }
}));

app.use('/api/products', createProxyMiddleware({
  target: PRODUCT_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Product service unavailable' }) }
}));

app.use('/api/cart', createProxyMiddleware({
  target: CART_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Cart service unavailable' }) }
}));

app.use('/api/orders', createProxyMiddleware({
  target: ORDER_SERVICE,
  changeOrigin: true,
  on: { error: (err, req, res) => res.status(503).json({ success: false, message: 'Order service unavailable' }) }
}));

app.use('*', (req, res) => {
  res.status(404).json({ success: false, message: 'Route not found' });
});

app.listen(PORT, () => {
  console.log(`API Gateway running on port ${PORT}`);
});
'''

# Create all files
for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
    with open(filepath, 'w') as f:
        f.write(content.lstrip('\n'))
    print(f'Created: {filepath}')

print('\nAll files created successfully!')
