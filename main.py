import argparse

from pythonosc.dispatcher import Dispatcher
from pythonosc import osc_server
from pythonosc import udp_client

numb1: float = 0
numb2: float = 0
numb_str = ""
op: int
res: float
stage: int = 0


def send_result(value):

    digits = list(str(value))
    length = len(digits)
    address = "/avatar/parameters/res_0"

    for i in range(len(digits)):
        length = length - 1
        print(digits[length])
        address_builder = address + str(i+1)
        client = udp_client.SimpleUDPClient("127.0.0.1", 9000)
        client.send_message(address_builder, digits[length])

def as_bool(value) -> bool:
    # OSC can deliver bools, ints, floats, or strings depending on sender
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"1", "true", "t", "yes", "y", "on"}:
            return True
        if v in {"0", "false", "f", "no", "n", "off", ""}:
            return False
    raise ValueError(f"Can't interpret as bool: {value!r} ({type(value).__name__})")


def numb_handler(unused_addr, *args):
    raw = args[0] if args else 0
    global stage
    global numb_str

    if raw == 0:
        return
    elif raw == 10:
        numb_str = numb_str + "."
        print(numb_str)
        return
    elif raw == 11:
        numb_str = numb_str + "0"
        print(numb_str)
        return
    else:
        numb_str = numb_str + str(raw)
        print(numb_str)
        return


def op_handler(unused_addr, *args):
    global stage
    global op
    global numb_str
    global numb1
    op = args[0] if args else 0

    if op == 0:
        return

    print(op)
    numb1 = float(numb_str)
    stage = 1
    numb_str = ""
    print(f"Number 1 is: {numb1} ")


def exe_handler(unused_addr, *args):
    raw = args[0] if args else False
    send = as_bool(raw)
    if not send:
        return
    print(f'Executing command')
    global numb1
    global numb2
    global numb_str
    global stage
    global op

    numb2 = float(numb_str)
    print(f"Number 2 is: {numb2} ")
    print(f"{numb1}, {op} , {numb2}")
    global res
    if op == 1:
        res = numb1 + numb2
    elif op == 2:
        res = numb1 - numb2
    elif op == 3:
        res = numb1 * numb2
    elif op == 4:
        res = numb1 / numb2

    print(f'Answer is: {res}')
    send_result(res)

    stage = 0
    numb_str = ""
    op = 0
    numb1 = 0
    numb2 = 0


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--ip",
                        default="127.0.0.1", help="The ip to listen on")
    parser.add_argument("--port",
                        type=int, default=9001, help="The port to listen on")
    args = parser.parse_args()

    dispatcher = Dispatcher()
    dispatcher.map("/avatar/parameters/numb1", numb_handler)
    # dispatcher.map("/avatar/parameters/numb2", numb2_handler)
    dispatcher.map("/avatar/parameters/op", op_handler)
    dispatcher.map("/avatar/parameters/send", exe_handler)

    server = osc_server.ThreadingOSCUDPServer(
        (args.ip, args.port), dispatcher)
    print("Serving on {}".format(server.server_address))
    server.serve_forever()
