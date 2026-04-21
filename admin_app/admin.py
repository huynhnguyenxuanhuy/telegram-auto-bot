from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, Response, session

from config import SECRET_KEY, ADMIN_APP_HOST, ADMIN_APP_PORT, BOT_NAME
from database.init_db import init_database
from services.keyword_service import (
    search_keywords,
    get_keyword_stats,
    get_keyword_by_id,
    add_keyword,
    update_keyword,
    delete_keyword,
    toggle_keyword_status,
)
from services.chat_service import (
    search_chat_logs,
    get_chat_log_stats,
    export_chat_logs_csv,
)
from services.settings_service import get_shop_settings, update_shop_settings
from services.auth_service import authenticate_admin, is_logged_in, has_role
from services.admin_service import (
    get_all_admins,
    get_admin_stats,
    get_admin_by_id,
    create_admin,
    update_admin,
    update_admin_password,
    delete_admin,
)

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)
app.secret_key = SECRET_KEY


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not is_logged_in(session):
            flash("Bạn cần đăng nhập để truy cập.")
            return redirect(url_for("login_page"))
        return view_func(*args, **kwargs)
    return wrapper


def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if not is_logged_in(session):
                flash("Bạn cần đăng nhập để truy cập.")
                return redirect(url_for("login_page"))

            if not has_role(session, allowed_roles):
                flash("Bạn không có quyền truy cập chức năng này.")
                return redirect(url_for("index"))
            return view_func(*args, **kwargs)
        return wrapper
    return decorator


@app.context_processor
def inject_global_data():
    return {
        "current_admin_id": session.get("admin_id"),
        "current_admin_username": session.get("admin_username"),
        "current_admin_full_name": session.get("admin_full_name"),
        "current_admin_role": session.get("admin_role"),
    }


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if is_logged_in(session):
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Vui lòng nhập username và password.")
            return redirect(url_for("login_page"))

        admin = authenticate_admin(username, password)

        if not admin:
            flash("Sai tài khoản, mật khẩu hoặc tài khoản đã bị khóa.")
            return redirect(url_for("login_page"))

        session["admin_id"] = admin["id"]
        session["admin_username"] = admin["username"]
        session["admin_full_name"] = admin["full_name"]
        session["admin_role"] = admin["role"]

        flash("Đăng nhập thành công.")
        return redirect(url_for("index"))

    return render_template(
        "login.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
    )


@app.route("/logout")
@login_required
def logout_page():
    session.clear()
    flash("Bạn đã đăng xuất.")
    return redirect(url_for("login_page"))


@app.route("/")
@login_required
def index():
    keyword_search = request.args.get("keyword_search", "").strip()
    keyword_status = request.args.get("keyword_status", "").strip()
    keyword_page = max(int(request.args.get("keyword_page", 1)), 1)

    log_search = request.args.get("log_search", "").strip()
    log_source = request.args.get("log_source", "").strip()
    log_page = max(int(request.args.get("log_page", 1)), 1)

    keyword_result = search_keywords(
        search=keyword_search,
        status=keyword_status,
        page=keyword_page,
        per_page=8
    )

    log_result = search_chat_logs(
        search=log_search,
        source=log_source,
        page=log_page,
        per_page=8
    )

    return render_template(
        "index.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
        keyword_stats=get_keyword_stats(),
        chat_stats=get_chat_log_stats(),
        keywords=keyword_result["items"],
        keyword_pagination=keyword_result,
        chat_logs=log_result["items"],
        log_pagination=log_result,
        current_keyword_search=keyword_search,
        current_keyword_status=keyword_status,
        current_log_search=log_search,
        current_log_source=log_source,
    )


@app.route("/add", methods=["GET", "POST"])
@login_required
@role_required(["super_admin", "manager"])
def add_keyword_page():
    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()
        reply = request.form.get("reply", "").strip()
        is_active = 1 if request.form.get("is_active", "1") == "1" else 0

        if not keyword or not reply:
            flash("Keyword và reply không được để trống.")
            return redirect(url_for("add_keyword_page"))

        try:
            add_keyword(keyword, reply, is_active)
            flash("Thêm keyword thành công.")
            return redirect(url_for("index"))
        except Exception as error:
            flash("Lỗi khi thêm keyword: {0}".format(error))
            return redirect(url_for("add_keyword_page"))

    return render_template(
        "add_keyword.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
    )


@app.route("/edit/<int:keyword_id>", methods=["GET", "POST"])
@login_required
@role_required(["super_admin", "manager"])
def edit_keyword_page(keyword_id: int):
    keyword_data = get_keyword_by_id(keyword_id)

    if not keyword_data:
        flash("Không tìm thấy keyword.")
        return redirect(url_for("index"))

    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()
        reply = request.form.get("reply", "").strip()
        is_active = 1 if request.form.get("is_active", "1") == "1" else 0

        if not keyword or not reply:
            flash("Keyword và reply không được để trống.")
            return redirect(url_for("edit_keyword_page", keyword_id=keyword_id))

        try:
            update_keyword(keyword_id, keyword, reply, is_active)
            flash("Cập nhật keyword thành công.")
            return redirect(url_for("index"))
        except Exception as error:
            flash("Lỗi khi cập nhật keyword: {0}".format(error))
            return redirect(url_for("edit_keyword_page", keyword_id=keyword_id))

    return render_template(
        "edit_keyword.html",
        item=keyword_data,
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
    )


@app.route("/toggle/<int:keyword_id>", methods=["POST"])
@login_required
@role_required(["super_admin", "manager"])
def toggle_keyword_page(keyword_id: int):
    try:
        toggle_keyword_status(keyword_id)
        flash("Đã đổi trạng thái keyword.")
    except Exception as error:
        flash("Lỗi khi đổi trạng thái: {0}".format(error))

    return redirect(url_for("index"))


@app.route("/delete/<int:keyword_id>", methods=["POST"])
@login_required
@role_required(["super_admin", "manager"])
def delete_keyword_page(keyword_id: int):
    try:
        delete_keyword(keyword_id)
        flash("Xóa keyword thành công.")
    except Exception as error:
        flash("Lỗi khi xóa keyword: {0}".format(error))

    return redirect(url_for("index"))


@app.route("/settings", methods=["GET", "POST"])
@login_required
@role_required(["super_admin", "manager"])
def settings_page():
    if request.method == "POST":
        shop_name = request.form.get("shop_name", "").strip()
        hotline = request.form.get("hotline", "").strip()
        zalo = request.form.get("zalo", "").strip()
        address = request.form.get("address", "").strip()

        if not shop_name:
            flash("Tên shop không được để trống.")
            return redirect(url_for("settings_page"))

        try:
            update_shop_settings(shop_name, hotline, zalo, address)
            flash("Cập nhật thông tin shop thành công.")
            return redirect(url_for("settings_page"))
        except Exception as error:
            flash("Lỗi khi cập nhật settings: {0}".format(error))
            return redirect(url_for("settings_page"))

    return render_template(
        "settings.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
    )


@app.route("/admins")
@login_required
@role_required(["super_admin"])
def admins_page():
    return render_template(
        "admins.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
        admins=get_all_admins(),
        admin_stats=get_admin_stats(),
    )


@app.route("/admins/add", methods=["GET", "POST"])
@login_required
@role_required(["super_admin"])
def add_admin_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        role = request.form.get("role", "staff").strip()
        is_active = 1 if request.form.get("is_active", "1") == "1" else 0

        if not username or not full_name or not password:
            flash("Username, họ tên và mật khẩu không được để trống.")
            return redirect(url_for("add_admin_page"))

        try:
            create_admin(username, full_name, email, password, role, is_active)
            flash("Tạo admin thành công.")
            return redirect(url_for("admins_page"))
        except Exception as error:
            flash("Lỗi khi tạo admin: {0}".format(error))
            return redirect(url_for("add_admin_page"))

    return render_template(
        "add_admin.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
    )


@app.route("/admins/edit/<int:admin_id>", methods=["GET", "POST"])
@login_required
@role_required(["super_admin"])
def edit_admin_page(admin_id: int):
    admin_data = get_admin_by_id(admin_id)

    if not admin_data:
        flash("Không tìm thấy admin.")
        return redirect(url_for("admins_page"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "staff").strip()
        is_active = 1 if request.form.get("is_active", "1") == "1" else 0
        new_password = request.form.get("new_password", "").strip()

        if not username or not full_name:
            flash("Username và họ tên không được để trống.")
            return redirect(url_for("edit_admin_page", admin_id=admin_id))

        try:
            update_admin(admin_id, username, full_name, email, role, is_active)

            if new_password:
                update_admin_password(admin_id, new_password)

            flash("Cập nhật admin thành công.")
            return redirect(url_for("admins_page"))
        except Exception as error:
            flash("Lỗi khi cập nhật admin: {0}".format(error))
            return redirect(url_for("edit_admin_page", admin_id=admin_id))

    return render_template(
        "edit_admin.html",
        bot_name=BOT_NAME,
        shop_settings=get_shop_settings(),
        item=admin_data,
    )


@app.route("/admins/delete/<int:admin_id>", methods=["POST"])
@login_required
@role_required(["super_admin"])
def delete_admin_page(admin_id: int):
    if admin_id == session.get("admin_id"):
        flash("Bạn không thể xóa chính tài khoản đang đăng nhập.")
        return redirect(url_for("admins_page"))

    try:
        delete_admin(admin_id)
        flash("Xóa admin thành công.")
    except Exception as error:
        flash("Lỗi khi xóa admin: {0}".format(error))

    return redirect(url_for("admins_page"))


@app.route("/export/chat-logs")
@login_required
@role_required(["super_admin", "manager"])
def export_chat_logs():
    csv_content = export_chat_logs_csv()

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=chat_logs.csv"},
    )


def main() -> None:
    init_database()
    app.run(host=ADMIN_APP_HOST, port=ADMIN_APP_PORT, debug=True)


if __name__ == "__main__":
    main()