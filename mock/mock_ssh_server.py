import asyncio
from asyncssh import SSHServer, create_server

class MockSwitchServer(SSHServer):
    def __init__(self):
        self.username = "admin"
        self.password = "admin"

    def begin_auth(self, username):
        self._auth_user = username
        return True

    def password_auth_supported(self):
        return True

    def validate_password(self, password):
        return self._auth_user == self.username and password == self.password

    async def _run_command(self, process):
        cmd = process.get_command()
        resp = ""
        if cmd == "display version":
            resp = "H3C Comware Software, Version 7.1.070"
        elif cmd == "display vlan":
            resp = "VLAN ID  Name\n1        default"
        else:
            resp = f"mock output: {cmd}"
        process.stdout.write(resp + "\n")
        process.exit(0)

    async def run(self, process):
        await self._run_command(process)

async def main():
    server = MockSwitchServer()
    await create_server(lambda: server, host="127.0.0.1", port=2222)
    print("mock ssh 交换机启动在 127.0.0.1:2222")
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
