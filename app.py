from services.log_service import delete_log
from services.log_service import update_log
import os
from ipaddress import ip_address
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from db import init_db
from services.detection_service import EVENT_LEVELS
from services.log_service import add_log, generate_logs, get_logs, build_summary, build_trend

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(32)
init_db()

@app.route('/')
def index():
    records = get_logs()
    return render_template('index.html', logs=records[:10], summary=build_summary(records), trend=build_trend(records), events=EVENT_LEVELS)

@app.route('/logs')
def logs():
    level = request.args.get('level', 'ALL')
    keyword = request.args.get('keyword', '').strip()
    if level not in ('ALL', 'NORMAL', 'WARNING', 'DANGER'):
        level = 'ALL'
    return render_template('logs.html', logs=get_logs(level, keyword), level=level, keyword=keyword)

@app.route('/logs/<int:log_id>')
def log_detail(log_id):
    record = next((log for log in get_logs() if log['id'] == log_id), None)
    if record is None:
        abort(404)
    return render_template('detail.html', log=record)

@app.route('/logs/add', methods=['POST'])
def register_log():
    username = request.form.get('username', '').strip()
    address = request.form.get('ip_address', '').strip()
    event = request.form.get('event_type', '')
    description = request.form.get('description', '').strip()
    try:
        ip_address(address)
        if not username or len(username)>50 or event not in EVENT_LEVELS or len(description)>300:
            raise ValueError
    except ValueError:
        flash('IP 주소, 사용자 이름, 이벤트 및 설명을 확인하세요.', 'error')
        return redirect(url_for('index'))
    add_log(address, username, event, description)
    flash('로그를 등록했습니다.', 'success')
    return redirect(url_for('index'))

@app.route('/logs/generate', methods=['POST'])
def generate():
    try:
        count = int(request.form.get('count', ''))
        if not 1 <= count <= 50:
            raise ValueError
    except ValueError:
        flash('생성 건수는 1~50 사이 정수로 입력하세요.', 'error')
        return redirect(url_for('index'))
    generate_logs(count)
    flash(f'가상 로그 {count}건을 생성했습니다.', 'success')
    return redirect(url_for('index'))

@app.route('/api/logs')
def api_logs():
    records = get_logs()
    return jsonify(logs=records[:10], summary=build_summary(records), trend=build_trend(records))

@app.route('/settings')
def settings():
    return render_template('settings.html', events=EVENT_LEVELS)


@app.route('/logs/<int:log_id>/edit',
           methods=['GET', 'POST'])
def edit_log(log_id):

    record = next(
        (log for log in get_logs()
         if log['id'] == log_id),
        None
    )

    if record is None:
        abort(404)

    if request.method == 'POST':
        username = request.form.get(
            'username', '').strip()

        address = request.form.get(
            'ip_address', '').strip()

        event = request.form.get(
            'event_type', '')

        description = request.form.get(
            'description', '').strip()

        try:
            ip_address(address)

            if (not username
                or len(username) > 50
                or event not in EVENT_LEVELS
                or len(description) > 300):
                raise ValueError

        except ValueError:
            flash('입력값을 확인하세요.', 'error')

            return redirect(
                url_for('edit_log', log_id=log_id)
            )

        if not update_log(
            log_id, address, username,
            event, description
        ):
            abort(404)

        flash('로그를 수정했습니다.', 'success')

        return redirect(
            url_for('log_detail', log_id=log_id)
        )

    return render_template(
        'edit.html',
        log=record,
        events=EVENT_LEVELS
    )

@app.route('/logs/<int:log_id>/delete',
           methods=['POST'])
def remove_log(log_id):

    if not delete_log(log_id):
        abort(404)

    flash('로그를 삭제했습니다.', 'success')

    return redirect(url_for('logs'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
