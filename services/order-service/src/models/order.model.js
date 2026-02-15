const pool = require('../config/database');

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
