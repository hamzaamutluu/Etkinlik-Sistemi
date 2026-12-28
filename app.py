"""
AhmOrganizasyon - Çok Sayfalı (Multi-Page) Web Sunucusu ve RESTful API Denetleyicisi (Flask).
"""

import io
import os
import socket
from pathlib import Path
from typing import Any, Dict, Optional
from flask import Flask, abort, jsonify, redirect, render_template, request, send_file, session, url_for

from backend.database import DEFAULT_DB_PATH, init_db
from backend import services


def create_app(db_path: Optional[Path] = None) -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("AHM_SECRET_KEY", "ahm-organizasyon-hamza-secret-2026")
    app.config["DB_PATH"] = Path(db_path) if db_path else DEFAULT_DB_PATH
    app.config["JSON_AS_ASCII"] = False
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    init_db(app.config["DB_PATH"])

    def _db() -> Path:
        return app.config["DB_PATH"]

    def _current_user() -> Optional[Dict[str, Any]]:
        uid = session.get("user_id")
        if not uid:
            return None
        user = services.get_user_by_id(int(uid), _db())
        if not user:
            session.pop("user_id", None)
        return user

    def _detect_lan_ip() -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.15)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip if ip and not ip.startswith("127.") else ""
        except Exception:
            return ""

    @app.context_processor
    def inject_global_nav():
        user = _current_user()
        stacked_items = services.get_user_profile_dropdown_items(user, _db()) if user else []
        just_triggered_wheel = bool(session.pop("show_wheel_welcome_alert", False)) if user else False
        return {
            "nav_categories": services.list_categories(_db()),
            "current_user": user,
            "profile_stacked_items": stacked_items,
            "wheel_slices": services.WHEEL_SLICES,
            "trigger_wheel_welcome_alert": bool(user and not user["wheel_spun"] and just_triggered_wheel),
            "lan_ip": _detect_lan_ip(),
        }

    # ------------------- MULTI-PAGE HTML ROUTES -------------------
    @app.route("/")
    def home_page():
        # Davetiye linkiyle (?davet=DUGUN-XXX) girildiğinde aynı ana sayfa adresinde SADECE davetiye otomatik açılır!
        davet_code = request.args.get("davet", "").strip().upper()
        if davet_code:
            shared_inv = services.get_wedding_invitation_by_code(davet_code, _db())
            if shared_inv:
                return render_template("wedding_guest.html", invitation=shared_inv)

        categories = services.list_categories(_db())
        packages = services.list_packages(None, _db())
        events = services.list_events(db_path=_db())
        overview = services.get_platform_overview(_db())
        weddings = services.list_wedding_invitations(_db())
        initial_wedding = weddings[0] if weddings else None
        return render_template(
            "home.html",
            active_page="home",
            categories=categories,
            packages=packages,
            events=events,
            overview=overview,
            initial_wedding=initial_wedding,
        )

    @app.route("/kategoriler")
    def categories_page():
        categories = services.list_categories(_db())
        return render_template(
            "categories.html",
            active_page="categories",
            categories=categories,
        )

    @app.route("/kategori/<string:slug>")
    def category_detail_page(slug: str):
        cat = services.get_category_by_slug(slug, _db())
        if not cat:
            abort(404)
        packages = services.list_packages(slug, _db())
        events = services.list_events(category_slug=slug, db_path=_db())
        return render_template(
            "category_detail.html",
            active_page="categories",
            category=cat,
            packages=packages,
            events=events,
        )

    @app.route("/paketler")
    def packages_page():
        selected_slug = request.args.get("kategori", "dugun-nisan")
        categories = services.list_categories(_db())
        packages = services.list_packages(None, _db())
        return render_template(
            "packages.html",
            active_page="packages",
            categories=categories,
            packages=packages,
            selected_slug=selected_slug,
        )

    @app.route("/planla")
    def planner_page():
        categories = services.list_categories(_db())
        packages = services.list_packages(None, _db())
        overview = services.get_platform_overview(_db())
        selected_pkg_id = request.args.get("package_id", type=int)
        selected_cat_slug = request.args.get("kategori", "dugun-nisan")
        return render_template(
            "planner.html",
            active_page="planner",
            categories=categories,
            packages=packages,
            overview=overview,
            selected_pkg_id=selected_pkg_id,
            selected_cat_slug=selected_cat_slug,
        )

    @app.route("/davetiye")
    def invitation_page():
        code = request.args.get("kod", "AHM-204").strip().upper()
        wedding_code = request.args.get("dugun", "").strip().upper()
        events = services.list_events(db_path=_db())
        initial_event = services.get_event_by_code(code, _db()) or (events[0] if events else None)
        wedding_invitations = services.list_wedding_invitations(_db())
        initial_wedding = (
            services.get_wedding_invitation_by_code(wedding_code, _db())
            if wedding_code
            else (wedding_invitations[0] if wedding_invitations else None)
        )
        if not initial_wedding and wedding_invitations:
            initial_wedding = wedding_invitations[0]
        return render_template(
            "invitation.html",
            active_page="invitation",
            events=events,
            initial_event=initial_event,
            wedding_invitations=wedding_invitations,
            initial_wedding=initial_wedding,
        )

    @app.route("/giris")
    def login_page():
        if _current_user():
            return redirect(url_for("account_page"))
        tab = request.args.get("sekme", "login")
        return render_template("auth.html", active_page="auth", initial_tab=tab)

    @app.route("/kayit")
    def register_page():
        if _current_user():
            return redirect(url_for("account_page"))
        return render_template("auth.html", active_page="auth", initial_tab="register")

    @app.route("/hesabim")
    def account_page():
        user = _current_user()
        if not user:
            return redirect(url_for("login_page"))
        active_tab = request.args.get("sekme", "siparisler")
        overview = services.get_platform_overview(_db())
        my_orders = services.list_user_orders(user["id"], user["email"], _db())
        my_tickets = services.list_user_tickets(user["id"], _db())
        my_rsvps = services.list_user_rsvps(user["id"], user["email"], _db())
        my_weddings = services.list_user_wedding_invitations(user["id"], _db())
        available_events = services.list_events(db_path=_db())
        all_users = services.list_users(_db()) if user["is_admin"] else []
        all_tickets = services.list_all_tickets(_db()) if user["is_admin"] else []
        return render_template(
            "account.html",
            active_page="account",
            active_tab=active_tab,
            overview=overview,
            my_orders=my_orders,
            my_tickets=my_tickets,
            my_rsvps=my_rsvps,
            my_weddings=my_weddings,
            available_events=available_events,
            ticket_tiers=services.TICKET_TIERS,
            all_users=all_users,
            all_tickets=all_tickets,
        )

    @app.route("/cikis")
    def logout_page():
        session.clear()
        return redirect(url_for("home_page"))

    @app.route("/yonetim")
    def dashboard_page():
        user = _current_user()
        if not user or not user.get("is_admin"):
            return redirect(url_for("login_page"))
        categories = services.list_categories(_db())
        events = services.list_events(db_path=_db())
        overview = services.get_platform_overview(_db())
        all_users = services.list_users(_db())
        all_tickets = services.list_all_tickets(_db())
        all_weddings = services.list_wedding_invitations(_db())
        return render_template(
            "dashboard.html",
            active_page="dashboard",
            categories=categories,
            events=events,
            overview=overview,
            all_users=all_users,
            all_tickets=all_tickets,
            all_weddings=all_weddings,
        )

    @app.route("/d/<string:invite_code>")
    def shared_wedding_guest_page(invite_code: str):
        return redirect(url_for("home_page", davet=invite_code.strip().upper()))

    @app.route("/kurumsal")
    def about_page():
        overview = services.get_platform_overview(_db())
        return render_template(
            "about.html",
            active_page="about",
            overview=overview,
        )

    # ------------------- REST API ENDPOINTS -------------------
    @app.route("/api/overview", methods=["GET"])
    def api_overview():
        return jsonify(services.get_platform_overview(_db()))

    @app.route("/api/categories", methods=["GET"])
    def api_categories():
        return jsonify(services.list_categories(_db()))

    @app.route("/api/packages", methods=["GET"])
    def api_packages():
        category = request.args.get("category")
        return jsonify(services.list_packages(category, _db()))

    @app.route("/api/calculate-quote", methods=["POST"])
    def api_calculate_quote():
        data = request.get_json(silent=True) or {}
        base_price = int(data.get("base_price", 85000))
        per_guest_price = int(data.get("per_guest_price", 650))
        guest_capacity = int(data.get("guest_capacity", 150))
        table_size = int(data.get("table_size", 10))
        addons = data.get("addons", [])
        user = _current_user()
        wheel_pct = user["discount_percent"] if (user and user.get("has_active_discount")) else 0
        return jsonify(
            services.calculate_event_quote(
                base_price,
                per_guest_price,
                guest_capacity,
                addons,
                table_size,
                first_order_discount_pct=wheel_pct,
            )
        )

    @app.route("/api/events", methods=["GET"])
    def api_list_events():
        cat = request.args.get("category")
        st = request.args.get("status")
        q = request.args.get("q")
        return jsonify(services.list_events(cat, st, q, _db()))

    @app.route("/api/events/<string:event_code>", methods=["GET"])
    def api_get_event(event_code: str):
        ev = services.get_event_by_code(event_code, _db())
        if not ev:
            return jsonify({"error": "Etkinlik kodu bulunamadı."}), 404
        return jsonify(ev)

    @app.route("/api/events", methods=["POST"])
    def api_create_event():
        data = request.get_json(silent=True) or {}
        user = _current_user()
        try:
            created = services.create_event(
                data,
                _db(),
                user_id=user["id"] if user else None,
            )
            return jsonify(created), 201
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/events/<int:event_id>", methods=["PUT"])
    def api_update_event(event_id: int):
        data = request.get_json(silent=True) or {}
        updated = services.update_event(event_id, data, _db())
        if not updated:
            return jsonify({"error": "Güncellenecek etkinlik bulunamadı."}), 404
        return jsonify(updated)

    @app.route("/api/events/<int:event_id>", methods=["DELETE"])
    def api_delete_event(event_id: int):
        deleted = services.delete_event(event_id, _db())
        if not deleted:
            return jsonify({"error": "Silinecek etkinlik bulunamadı."}), 404
        return jsonify({"deleted": True, "id": event_id})

    @app.route("/api/events/<string:event_code>/rsvp", methods=["POST"])
    def api_add_rsvp(event_code: str):
        data = request.get_json(silent=True) or {}
        user = _current_user()
        try:
            updated_ev = services.add_rsvp_guest(
                event_code,
                data,
                _db(),
                user_id=user["id"] if user else None,
            )
            return jsonify(updated_ev), 201
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    # ------------------- AUTH & DIGITAL WEDDING INVITATION API -------------------
    @app.route("/api/auth/me", methods=["GET"])
    def api_auth_me():
        return jsonify({"user": _current_user()})

    @app.route("/api/auth/login", methods=["POST"])
    def api_auth_login():
        data = request.get_json(silent=True) or {}
        identifier = str(data.get("identifier", "")).strip()
        password = str(data.get("password", ""))
        user = services.authenticate_user(identifier, password, _db())
        if not user:
            return jsonify({"error": "Kullanıcı adı/e-posta veya şifre hatalı."}), 401
        session["user_id"] = user["id"]
        if not user["wheel_spun"]:
            session["show_wheel_welcome_alert"] = True
        return jsonify({"user": user})

    @app.route("/api/auth/register", methods=["POST"])
    def api_auth_register():
        data = request.get_json(silent=True) or {}
        try:
            user = services.register_user(data, _db())
            session["user_id"] = user["id"]
            session["show_wheel_welcome_alert"] = True
            return jsonify({"user": user}), 201
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/auth/logout", methods=["POST"])
    def api_auth_logout():
        session.clear()
        return jsonify({"logged_out": True})

    @app.route("/api/auth/profile", methods=["PUT"])
    def api_auth_update_profile():
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        data = request.get_json(silent=True) or {}
        try:
            updated = services.update_user_profile(user["id"], data, _db())
            return jsonify({"user": updated})
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/wedding-invitations", methods=["GET"])
    def api_list_wedding_invitations():
        return jsonify(services.list_wedding_invitations(_db()))

    @app.route("/api/wedding-invitations/<string:invite_code>", methods=["GET"])
    def api_get_wedding_invitation(invite_code: str):
        inv = services.get_wedding_invitation_by_code(invite_code, _db())
        if not inv:
            return jsonify({"error": "Düğün davetiyesi bulunamadı."}), 404
        return jsonify(inv)

    @app.route("/api/wedding-invitations", methods=["POST"])
    def api_create_wedding_invitation():
        data = request.get_json(silent=True) or {}
        user = _current_user()
        try:
            created = services.create_wedding_invitation(
                data,
                user_id=user["id"] if user else None,
                db_path=_db(),
            )
            return jsonify(created), 201
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/wedding-invitations/<string:invite_code>/rsvp", methods=["POST"])
    def api_wedding_guest_rsvp(invite_code: str):
        data = request.get_json(silent=True) or {}
        try:
            updated = services.add_wedding_guest_rsvp(invite_code, data, _db())
            return jsonify(updated), 201
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/my/spin-wheel", methods=["POST"])
    def api_my_spin_wheel():
        user = _current_user()
        if not user:
            return jsonify({"error": "Şans çarkını çevirmek için giriş yapmalısınız."}), 401
        try:
            result = services.spin_first_login_wheel(user["id"], _db())
            return jsonify(result)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/qr")
    def api_generate_qr():
        target = request.args.get("data", "").strip() or "https://ahmorganizasyon.local"
        try:
            import qrcode
            qr = qrcode.QRCode(box_size=8, border=2)
            qr.add_data(target)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#23050D", back_color="#FFFDF9")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            buf.seek(0)
            return send_file(buf, mimetype="image/png")
        except Exception:
            abort(500)

    @app.route("/api/envelope-preview/<string:invite_code>.png")
    def api_envelope_og_preview(invite_code: str):
        """WhatsApp link önizlemesinde kapalı bordo mektup görseli üretir."""
        inv = services.get_wedding_invitation_by_code(invite_code, _db())
        bride = inv["bride_name"] if inv else "Gelin"
        groom = inv["groom_name"] if inv else "Damat"
        try:
            from PIL import Image, ImageDraw
            im = Image.new("RGB", (1200, 630), "#1A050B")
            dr = ImageDraw.Draw(im)
            # Envelope body
            dr.rounded_rectangle([240, 120, 960, 520], radius=28, fill="#5E1123", outline="#DFC3A0", width=4)
            # Top triangular flap
            dr.polygon([(245, 125), (955, 125), (600, 335)], fill="#7D152D", outline="#DFC3A0")
            # Red satin ribbon band & bow across envelope
            dr.rectangle([242, 312, 958, 344], fill="#C81E3A")
            dr.ellipse([522, 278, 596, 346], fill="#DC2646", outline="#991B30", width=3)
            dr.ellipse([604, 278, 678, 346], fill="#DC2646", outline="#991B30", width=3)
            dr.polygon([(586, 335), (546, 412), (576, 418), (600, 345)], fill="#B91C38")
            dr.polygon([(614, 335), (654, 412), (624, 418), (600, 345)], fill="#B91C38")
            dr.rounded_rectangle([580, 304, 620, 348], radius=10, fill="#9F122D", outline="#FCA5A5", width=2)
            dr.text((490, 455), f"{bride} & {groom}", fill="#FAF6F0")
            buf = io.BytesIO()
            im.save(buf, format="PNG")
            buf.seek(0)
            return send_file(buf, mimetype="image/png")
        except Exception:
            abort(404)

    # ------------------- LOGGED-IN USER PERSONAL MANAGEMENT API (/api/my/...) -------------------
    @app.route("/api/my/summary", methods=["GET"])
    def api_my_summary():
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        return jsonify({
            "user": user,
            "orders": services.list_user_orders(user["id"], user["email"], _db()),
            "tickets": services.list_user_tickets(user["id"], _db()),
            "rsvps": services.list_user_rsvps(user["id"], user["email"], _db()),
            "weddings": services.list_user_wedding_invitations(user["id"], _db()),
        })

    @app.route("/api/my/orders/<int:event_id>", methods=["PUT"])
    def api_my_update_order(event_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        data = request.get_json(silent=True) or {}
        try:
            updated = services.update_user_order(user, event_id, data, _db())
            return jsonify(updated)
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/orders/<int:event_id>", methods=["DELETE"])
    def api_my_delete_order(event_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        try:
            deleted = services.delete_user_order(user, event_id, _db())
            if not deleted:
                return jsonify({"error": "Sipariş bulunamadı."}), 404
            return jsonify({"deleted": True, "id": event_id})
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/tickets", methods=["POST"])
    def api_my_create_ticket():
        user = _current_user()
        if not user:
            return jsonify({"error": "Bilet veya davet giriş kartı almak için giriş yapmalısınız."}), 401
        data = request.get_json(silent=True) or {}
        try:
            ticket = services.create_user_ticket(user, data, _db())
            return jsonify(ticket), 201
        except (LookupError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/my/tickets/<int:ticket_id>", methods=["PUT"])
    def api_my_update_ticket(ticket_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        data = request.get_json(silent=True) or {}
        try:
            updated = services.update_user_ticket(user, ticket_id, data, _db())
            return jsonify(updated)
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/tickets/<int:ticket_id>", methods=["DELETE"])
    def api_my_delete_ticket(ticket_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        try:
            deleted = services.delete_user_ticket(user, ticket_id, _db())
            if not deleted:
                return jsonify({"error": "Bilet bulunamadı."}), 404
            return jsonify({"deleted": True, "id": ticket_id})
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/rsvps/<int:rsvp_id>", methods=["PUT"])
    def api_my_update_rsvp(rsvp_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        data = request.get_json(silent=True) or {}
        try:
            updated = services.update_user_rsvp(user, rsvp_id, data, _db())
            return jsonify(updated)
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/rsvps/<int:rsvp_id>", methods=["DELETE"])
    def api_my_delete_rsvp(rsvp_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        try:
            deleted = services.delete_user_rsvp(user, rsvp_id, _db())
            if not deleted:
                return jsonify({"error": "LCV kaydı bulunamadı."}), 404
            return jsonify({"deleted": True, "id": rsvp_id})
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/wedding-invitations/<int:inv_id>", methods=["PUT"])
    def api_my_update_wedding_invitation(inv_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        data = request.get_json(silent=True) or {}
        try:
            updated = services.update_user_wedding_invitation(user, inv_id, data, _db())
            return jsonify(updated)
        except LookupError as exc:
            return jsonify({"error": str(exc)}), 404
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    @app.route("/api/my/wedding-invitations/<int:inv_id>", methods=["DELETE"])
    def api_my_delete_wedding_invitation(inv_id: int):
        user = _current_user()
        if not user:
            return jsonify({"error": "Oturum açmanız gerekiyor."}), 401
        try:
            deleted = services.delete_user_wedding_invitation(user, inv_id, _db())
            if not deleted:
                return jsonify({"error": "Davetiye bulunamadı."}), 404
            return jsonify({"deleted": True, "id": inv_id})
        except PermissionError as exc:
            return jsonify({"error": str(exc)}), 403

    return app


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(host="0.0.0.0", port=5000, debug=False)
