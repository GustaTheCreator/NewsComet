# End-to-end smoke test (Linux). Run with: make test
import os, shutil, socket, subprocess, tempfile, time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def program(name, *args):
    return subprocess.Popen([os.path.join(root, name), *args], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def say(process, line):
    process.stdin.write((line + '\n').encode())
    process.stdin.flush()
    time.sleep(0.5)


def ask(sock, text):
    sock.sendall(text.encode())
    time.sleep(0.2)
    return sock.recv(2048).decode(errors='replace')


def session(user, password):
    sock = socket.create_connection(('127.0.0.1', 9000), timeout=5)
    sock.recv(2048)
    ask(sock, user)
    answer = ask(sock, password)
    assert 'Login efetuado' in answer, answer
    return sock


with tempfile.TemporaryDirectory() as tmp:
    # the server edits the users file, so it runs on a copy
    shutil.copytree(os.path.join(root, 'data'), os.path.join(tmp, 'data'))
    os.chdir(tmp)
    server = program('news_server.exe')
    try:
        time.sleep(2.5)

        writer = session('ana', 'an123')
        assert 'sucesso' in ask(writer, 'CREATE_TOPIC 1 World news')
        assert 'demasiado longo' in ask(writer, 'CREATE_TOPIC 2 ' + 'x' * 700)
        assert 'inv' in ask(writer, '   ')
        writer.close()  # drops the connection without QUIT

        client = program('news_client.exe', '127.0.0.1', '9000')
        time.sleep(0.5)
        for line in ('jorge', 'jg123', 'SUBSCRIBE_TOPIC abc', 'SUBSCRIBE_TOPIC 1'):
            say(client, line)

        # a different session from the one that created the topic
        other = session('tiago', 'tg123')
        assert 'enviada' in ask(other, 'SEND_NEWS 1 first story')
        assert 'enviada' in ask(other, 'SEND_NEWS 1 second')
        time.sleep(0.5)
        say(client, 'READ_NEWS 1')
        say(client, 'QUIT')
        output = client.communicate(timeout=5)[0].decode(errors='replace')
        assert ' - first story' in output and ' - second\n' in output, output

        admin = program('news_admin.exe', '127.0.0.1', '8999')
        time.sleep(0.5)
        for line in ('LOGIN admin admin', 'DEL_USER', 'ADD_USER zed zz 1', 'DEL_USER ana', 'LIST_USERS', 'QUIT_SERVER', 'QUIT'):
            say(admin, line)
        output = admin.communicate(timeout=10)[0].decode(errors='replace')
        listed = output.split('Lista de utilizadores:')[1].split('>>>')[0].split()
        assert listed == ['admin', 'jorge', 'manuel', 'tiago', 'zed'], output
        server.wait(timeout=10)
    finally:
        if server.poll() is None:
            server.kill()
        os.chdir(root)

print('OK')
