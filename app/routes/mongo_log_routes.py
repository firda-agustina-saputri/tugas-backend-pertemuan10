from flask import Blueprint, jsonify, request
from app.models.product_model import Product, db

product_db_bp = Blueprint("product_db", __name__, url_prefix="/api/v1/db/products")

# 1. READ: Ambil Semua Produk dari MySQL
@product_db_bp.route("", methods=["GET"])
def get_all_products():
    items = Product.query.all()
    return jsonify(
        {"status": "success", "data": [item.to_dict() for item in items]}
    ), 200

# 2. READ BY ID: Ambil Detail Satu Produk Berdasarkan Primary Key
@product_db_bp.route("/<int:product_id>", methods=["GET"])
def get_product_by_id(product_id):
    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404
    return jsonify({"status": "success", "data": item.to_dict()}), 200

# 3. CREATE: Simpan Produk Baru ke MySQL
@product_db_bp.route("", methods=["POST"])
def create_product():
    data = request.get_json()
    if not data or not data.get("name") or not data.get("price"):
        return jsonify({"status": "fail", "message": "Nama dan harga wajib diisi"}), 400
    
    try:
        new_item = Product(
            name=data["name"], price=data["price"], stock=data.get("stock", 0)
        )
        db.session.add(new_item)
        db.session.commit()
        return jsonify(
            {
                "status": "success",
                "message": "Produk tersimpan di DB",
                "data": new_item.to_dict(),
            }
        ), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

# 4. UPDATE: Perbarui Produk Berdasarkan ID
@product_db_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404
    
    data = request.get_json()
    item.name = data.get("name", item.name)
    item.price = data.get("price", item.price)
    item.stock = data.get("stock", item.stock)
    
    db.session.commit()
    return jsonify(
        {
            "status": "success",
            "message": "Produk berhasil diperbarui",
            "data": item.to_dict(),
        }
    ), 200

# 5. DELETE: Hapus Produk dari MySQL
@product_db_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404
    
    db.session.delete(item)
    db.session.commit()
    return jsonify(
        {"status": "success", "message": "Produk berhasil dihapus dari DB"}
    ), 200