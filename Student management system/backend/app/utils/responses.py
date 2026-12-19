from flask import jsonify


def success(data, status=200):
    return jsonify({"data": data}), status


def paginated(items, page, per_page, total):
    pages = (total + per_page - 1) // per_page if total else 0
    return jsonify({
        "data": items,
        "meta": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
        },
    })
