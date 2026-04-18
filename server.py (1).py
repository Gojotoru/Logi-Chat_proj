import socket
import threading


class ChatServer:
    def __init__(self, host='0.0.0.0', port=8080):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.clients = []  # Список об'єктів socket
        self.lock = threading.Lock()

    def start(self):
        self.server_socket.bind(('0.0.0.0', 8080))
        self.server_socket.listen(10)
        print("[*] Сервер запущено. Чекаю на підключення...")

        while True:
            conn, addr = self.server_socket.accept()
            with self.lock:
                self.clients.append(conn)
            threading.Thread(target=self.handle_client, args=(conn,), daemon=True).start()

    def handle_client(self, conn):
        buffer = ""
        while True:
            try:
                data = conn.recv(1024 * 1024).decode('utf-8')
                if not data: break
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():  # Перевірка на порожній рядок
                        self.broadcast(line + "\n", conn)
            except:
                break

        with self.lock:
            if conn in self.clients: self.clients.remove(conn)
        conn.close()

    def broadcast(self, message, sender_conn):
        with self.lock:
            for client in self.clients:
                if client != sender_conn:
                    try:
                        client.sendall(message.encode('utf-8'))
                    except:
                        pass


if __name__ == "__main__":
    ChatServer().start()