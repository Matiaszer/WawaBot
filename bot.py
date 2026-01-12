import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import random
import math
import asyncio
import itertools

# Cargar las variables de entorno del archivo .env
load_dotenv('token.env')  # Especifica el nombre del archivo aquí
TOKEN = os.getenv('DISCORD_TOKEN')

# La variable intents almacena los privilegios del bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='$', intents=intents)

# STORAGE de sesiones por usuario y juego -> mantiene victorias/derrotas/empates
game_sessions = {}  # key = (user_id, game_name) -> {'wins':int,'losses':int,'ties':int,'data':{}}

def get_session(user_id, game_name):
    key = (user_id, game_name)
    if key not in game_sessions:
        game_sessions[key] = {'wins':0, 'losses':0, 'ties':0, 'data':{}}
    return game_sessions[key]

async def preguntar_replay(channel, author, game_name, timeout=30.0):
    session = get_session(author.id, game_name)
    stats = f"Partida: {game_name} — W:{session['wins']} L:{session['losses']} T:{session['ties']}"
    await channel.send(f"{stats}\n¿Quieres jugar otra vez? (si/no)")
    try:
        resp = await bot.wait_for('message', timeout=timeout,
                                  check=lambda m: m.author == author and m.channel == channel)
        return resp.content.strip().lower() in ('si','s','y','yes')
    except Exception:
        await channel.send("Tiempo agotado. Volviendo al menú.")
        return False

@bot.event
async def on_ready():
    print(f'Hemos iniciado sesión como {bot.user}')

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send("Hi!")
    elif message.content.startswith('$bye'):
        await message.channel.send("\U0001f642")
    elif message.content.startswith('/gato'):
        await iniciar_tictactoe(message)
    elif message.content.startswith('/ahorcado'):
        await iniciar_ahorcado(message)
    elif message.content.startswith('/piedra'):
        await jugar_piedra_papel_tijera(message)
    elif message.content.startswith('/adivina'):
        await adivina_el_numero(message)
    elif message.content.startswith('/veintiuno'):
        await jugar_veintiuno(message)
    elif message.content.startswith('/dados'):
        await jugar_dados(message)
    elif message.content.startswith('/trivia'):
        await jugar_trivia(message)
    elif message.content.startswith('/blackjack'):
        await jugar_blackjack(message)
    elif message.content.startswith('/poker'):
        await jugar_poker(message)
    elif message.content.startswith('/help'):
        ayuda = (
            "Comandos disponibles:\n"
            "/gato - Jugar Tic Tac Toe\n"
            "/ahorcado - Jugar al Ahorcado\n"
            "/piedra [opción] - Jugar Piedra, Papel o Tijera (elige piedra, papel o tijera)\n"
            "/adivina - Adivina el número entre 1 y 100\n"
            "/veintiuno - Jugar al 21\n"
            "/dados - Jugar a los Dados\n"
            "/trivia - Jugar a la Trivia\n"
            "/blackjack - Jugar al Blackjack\n"
            "/poker - Jugar Poker (jugador vs bot)\n"
        )
        await message.channel.send(ayuda)

    await bot.process_commands(message)

async def mostrar_tablero(channel, tablero):
    await channel.send(f"""
{tablero[0]} | {tablero[1]} | {tablero[2]}
---------
{tablero[3]} | {tablero[4]} | {tablero[5]}
---------
{tablero[6]} | {tablero[7]} | {tablero[8]}
""")

def verificar_ganador(tablero, jugador):
    combinaciones_ganadoras = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],
        [0, 3, 6], [1, 4, 7], [2, 5, 8],
        [0, 4, 8], [2, 4, 6]
    ]
    return any(all(tablero[i] == jugador for i in combinacion) for combinacion in combinaciones_ganadoras)

async def iniciar_tictactoe(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'tictactoe')
    while True:
        await channel.send("¡Vamos a jugar Tic Tac Toe!")
        tablero = ['1','2','3','4','5','6','7','8','9']
        jugador = 'X'
        while True:
            await mostrar_tablero(channel, tablero)
            if jugador == 'X':
                await channel.send(f"Tu turno, {author.mention}. Elige un número del 1 al 9:")
                try:
                    respuesta = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
                    movimiento = int(respuesta.content) - 1
                    if tablero[movimiento] in ['X', 'O']:
                        await channel.send("Esa posición ya está ocupada. Intenta de nuevo.")
                        continue
                    tablero[movimiento] = 'X'
                except (ValueError, IndexError):
                    await channel.send("Entrada inválida. Por favor, elige un número del 1 al 9.")
                    continue
                except Exception:
                    await channel.send("Tiempo agotado. Fin del juego.")
                    break
                jugador = 'O'
            else:
                movimiento = random.choice([i for i in range(9) if tablero[i] not in ['X','O']])
                tablero[movimiento] = 'O'
                jugador = 'X'

            if verificar_ganador(tablero, 'X'):
                await mostrar_tablero(channel, tablero)
                await channel.send(f"¡Felicidades {author.mention}, has ganado!")
                session['wins'] += 1
                break
            elif verificar_ganador(tablero, 'O'):
                await mostrar_tablero(channel, tablero)
                await channel.send("¡El bot ha ganado!")
                session['losses'] += 1
                break
            elif all(c in ['X','O'] for c in tablero):
                await mostrar_tablero(channel, tablero)
                await channel.send("¡Es un empate!")
                session['ties'] += 1
                break

        again = await preguntar_replay(channel, author, 'tictactoe')
        if not again:
            return

async def iniciar_ahorcado(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'ahorcado')
    palabras = [
        "python", "discord", "bot", "programacion", "ahorcado",
        "desarrollo", "inteligencia", "artificial", "algoritmo", "funcion",
        "variable", "sintaxis", "compilador", "depuracion", "excepcion",
        "paradigma", "recursividad", "modulo", "paquete", "biblioteca"
    ]
    while True:
        palabra_secreta = random.choice(palabras)
        letras_adivinadas = []
        intentos = 6

        await channel.send("¡Vamos a jugar al ahorcado!")
        
        while intentos > 0:
            estado_palabra = ' '.join([letra if letra in letras_adivinadas else '_' for letra in palabra_secreta])
            await channel.send(f"Palabra: {estado_palabra}")
            await channel.send(f"Te quedan {intentos} intentos. Adivina una letra:")
            
            try:
                respuesta = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
                letra = respuesta.content.lower()
                if letra in letras_adivinadas:
                    await channel.send("Ya has adivinado esa letra. Intenta con otra.")
                    continue
                if letra in palabra_secreta:
                    letras_adivinadas.append(letra)
                    if all(l in letras_adivinadas for l in palabra_secreta):
                        await channel.send(f"¡Felicidades {author.mention}, has adivinado la palabra: {palabra_secreta}!");
                        session['wins'] += 1
                        break
                else:
                    letras_adivinadas.append(letra)
                    intentos -= 1
            except Exception:
                await channel.send("Entrada inválida o tiempo agotado. Fin del juego.")
                break

        if intentos == 0:
            await channel.send(f"¡Has perdido! La palabra era: {palabra_secreta}")
            session['losses'] += 1

        again = await preguntar_replay(channel, author, 'ahorcado')
        if not again:
            return

async def jugar_piedra_papel_tijera(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'piedra')
    while True:
        if len(message.content.split()) < 2:
            await channel.send("Por favor, elige entre piedra, papel o tijera. Ejemplo: `/piedra papel`.")
            return
        
        eleccion_usuario = message.content.split()[1].lower()
        opciones = ["piedra","papel","tijera"]
        if eleccion_usuario not in opciones:
            await channel.send("Por favor, elige entre piedra, papel o tijera.")
            return
        
        eleccion_bot = random.choice(opciones)
        await channel.send(f"El bot eligió: {eleccion_bot}")

        if eleccion_usuario == eleccion_bot:
            await channel.send("¡Es un empate!")
            session['ties'] += 1
        elif (eleccion_usuario == "piedra" and eleccion_bot == "tijera") or \
             (eleccion_usuario == "papel" and eleccion_bot == "piedra") or \
             (eleccion_usuario == "tijera" and eleccion_bot == "papel"):
            await channel.channel.send if False else None  # placeholder to avoid lint
            await channel.send(f"¡Felicidades {author.mention}, ganaste!")
            session['wins'] += 1
        else:
            await channel.send("¡La wawa ganó!")
            session['losses'] += 1

        again = await preguntar_replay(channel, author, 'piedra')
        if not again:
            return
        else:
            await channel.send("Reenvía el comando /piedra con tu elección (por ejemplo `/piedra papel`).")
            try:
                msg = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author==author and m.channel==channel)
                message = msg
            except Exception:
                await channel.send("Tiempo agotado. Volviendo al menú.")
                return

async def adivina_el_numero(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'adivina')
    while True:
        numero_secreto = random.randint(1, 100)
        intentos = 0

        await channel.send("¡He elegido un número entre 1 y 100! Intenta adivinarlo.")

        while True:
            try:
                respuesta = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
                intento = int(respuesta.content)
                intentos += 1

                if intento < numero_secreto:
                    await channel.send("Demasiado bajo. Intenta de nuevo.")
                elif intento > numero_secreto:
                    await channel.send("Demasiado alto. Intenta de nuevo.")
                else:
                    await channel.send(f"¡Felicidades {author.mention}, adivinaste el número {numero_secreto} en {intentos} intentos!")
                    session['wins'] += 1
                    break
            except ValueError:
                await channel.send("Por favor, ingresa un número válido.")
            except Exception:
                await channel.send("Se acabó el tiempo. ¡Inténtalo de nuevo!")
                break

        again = await preguntar_replay(channel, author, 'adivina')
        if not again:
            return

async def jugar_veintiuno(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'veintiuno')
    while True:
        total = 0
        await channel.send("¡Vamos a jugar 21! Tienes que acercarte a 21 sin pasarte.")

        while total < 21:
            carta = random.randint(1, 11)
            total += carta
            await channel.send(f"Has sacado una carta de {carta}. Total: {total}")

            if total > 21:
                await channel.send("¡Te has pasado! Has perdido.")
                session['losses'] += 1
                break

            await channel.send("¿Quieres seguir jugando? (si/no)")
            try:
                respuesta = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
                if respuesta.content.lower() != "si":
                    break
            except Exception:
                await channel.send("Se acabó el tiempo. ¡Inténtalo de nuevo!")
                break

        if total <= 21:
            await channel.send(f"Tu total final es {total}. ¡Gracias por jugar!")
            session['wins'] += 1

        again = await preguntar_replay(channel, author, 'veintiuno')
        if not again:
            return

async def jugar_dados(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'dados')
    while True:
        await channel.send("¡Vamos a jugar a los dados! Tira los dados y veamos quién gana.")
        jugador1 = random.randint(1, 6)
        jugador2 = random.randint(1, 6)

        await channel.send(f"{author.mention} tiró un {jugador1}.")
        await channel.send(f"El bot tiró un {jugador2}.")

        if jugador1 > jugador2:
            await channel.send(f"¡Felicidades {author.mention}, ganaste!")
            session['wins'] += 1
        elif jugador1 < jugador2:
            await channel.send("¡El bot ganó!")
            session['losses'] += 1
        else:
            await channel.send("¡Es un empate!")
            session['ties'] += 1

        again = await preguntar_replay(channel, author, 'dados')
        if not again:
            return

async def jugar_trivia(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'trivia')
    preguntas = {
        "¿Cuál es la capital de Francia?": "paris",
        "¿Cuántos continentes hay en el mundo?": "siete",
        "¿Quién escribió 'Cien años de soledad'?": "garcia marquez",
        "¿Cuál es el océano más grande?": "pacifico",
        "¿Qué planeta es conocido como el planeta rojo?": "marte"
    }
    while True:
        pregunta, respuesta_correcta = random.choice(list(preguntas.items()))
        await channel.send(pregunta)

        try:
            respuesta = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
            if respuesta.content.lower() == respuesta_correcta:
                await channel.send(f"¡Correcto, {author.mention}!")
                session['wins'] += 1
            else:
                await channel.send(f"Incorrecto. La respuesta correcta era: {respuesta_correcta}.")
                session['losses'] += 1
        except Exception:
            await channel.send("Se acabó el tiempo. ¡Inténtalo de nuevo!")

        again = await preguntar_replay(channel, author, 'trivia')
        if not again:
            return

# Blackjack helpers
def draw_card():
    ranks = ['A'] + [str(n) for n in range(2,11)] + ['J','Q','K']
    suits = ['♥', '♦', '♣', '♠']
    return (random.choice(ranks), random.choice(suits))

def hand_to_string(hand):
    return ', '.join(f"{r}{s}" for r,s in hand)

def hand_value(hand):
    total = 0
    ace_count = 0
    for r,_ in hand:
        if r == 'A':
            total += 1
            ace_count += 1
        elif r in ('J','Q','K'):
            total += 10
        else:
            total += int(r)
    best = total
    for _ in range(ace_count):
        if best + 10 <= 21:
            best += 10
    return best

async def jugar_blackjack(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'blackjack')
    while True:
        player = [draw_card(), draw_card()]
        dealer = [draw_card(), draw_card()]

        await channel.send(f"Tus cartas: {hand_to_string(player)} (total {hand_value(player)}).")
        await channel.send(f"Carta visible del dealer: {dealer[0][0]}{dealer[0][1]}")

        while True:
            pv = hand_value(player)
            if pv == 21:
                await channel.send("Blackjack! (21)")
                session['wins'] += 1
                break
            if pv > 21:
                await channel.send(f"Te pasaste con {pv}. Has perdido.")
                session['losses'] += 1
                break

            await channel.send("¿Quieres pedir otra carta? (si/no)")
            try:
                resp = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
            except Exception:
                await channel.send("Tiempo agotado. Juego cancelado.")
                break

            txt = resp.content.strip().lower()
            if txt in ('si','s','y','yes'):
                player.append(draw_card())
                await channel.send(f"Has recibido: {player[-1][0]}{player[-1][1]}. Mano: {hand_to_string(player)} (total {hand_value(player)})")
                continue
            else:
                break

        player_total = hand_value(player)
        if player_total > 21:
            again = await preguntar_replay(channel, author, 'blackjack')
            if not again: return
            else: continue

        await channel.send(f"Dealer revela su mano: {hand_to_string(dealer)} (total {hand_value(dealer)})")

        while hand_value(dealer) < 17:
            await channel.send("Dealer pide carta...")
            await asyncio.sleep(1.0)
            dealer.append(draw_card())
            await channel.send(f"Dealer recibió: {dealer[-1][0]}{dealer[-1][1]}. Mano dealer: {hand_to_string(dealer)} (total {hand_value(dealer)})")

        dealer_total = hand_value(dealer)

        if dealer_total > 21:
            await channel.send(f"Dealer se pasó con {dealer_total}. ¡Ganaste!")
            session['wins'] += 1
        else:
            await channel.send(f"Tu total: {player_total} — Dealer: {dealer_total}")
            if player_total > dealer_total:
                await channel.send("¡Ganaste!")
                session['wins'] += 1
            elif player_total < dealer_total:
                await channel.send("Has perdido.")
                session['losses'] += 1
            else:
                await channel.send("Empate (push).")
                session['ties'] += 1

        again = await preguntar_replay(channel, author, 'blackjack')
        if not again:
            return

# --- POKER simple (5 cartas, jugador vs bot) ---
def crear_mazo():
    ranks = ['2','3','4','5','6','7','8','9','10','J','Q','K','A']
    suits = ['♥','♦','♣','♠']
    return [(r,s) for r in ranks for s in suits]

def mano_rank_simple(hand):
    vals = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'10':10,'J':11,'Q':12,'K':13,'A':14}
    ranks = sorted([vals[r] for r,_ in hand], reverse=True)
    suits = [s for _,s in hand]
    counts = {v:ranks.count(v) for v in set(ranks)}
    is_flush = len(set(suits)) == 1
    sorted_unique = sorted(set(ranks))
    is_straight = (len(sorted_unique)==5 and sorted_unique[-1]-sorted_unique[0]==4)
    if is_straight and is_flush:
        return (8, tuple(ranks))
    if 4 in counts.values():
        four = [k for k,v in counts.items() if v==4][0]
        other = [k for k in ranks if k!=four]
        return (7, (four,)+tuple(other))
    if 3 in counts.values() and 2 in counts.values():
        three = [k for k,v in counts.items() if v==3][0]
        pair = [k for k,v in counts.items() if v==2][0]
        return (6, (three,pair))
    if is_flush:
        return (5, tuple(ranks))
    if is_straight:
        return (4, tuple(ranks))
    if 3 in counts.values():
        three = [k for k,v in counts.items() if v==3][0]
        kickers = tuple([k for k in ranks if k!=three])
        return (3, (three,)+kickers)
    if list(counts.values()).count(2) == 2:
        pairs = sorted([k for k,v in counts.items() if v==2], reverse=True)
        kicker = [k for k in ranks if k not in pairs]
        return (2, tuple(pairs)+tuple(kicker))
    if 2 in counts.values():
        pair = [k for k,v in counts.items() if v==2][0]
        kickers = tuple([k for k in ranks if k!=pair])
        return (1, (pair,)+kickers)
    return (0, tuple(ranks))

def best_hand_rank(seven_cards):
    # devuelve la mejor mano posible entre las combinaciones de 5 cartas
    best = None
    best_combo = None
    for combo in itertools.combinations(seven_cards, 5):
        r = mano_rank_simple(combo)
        if best is None or r > best:
            best = r
            best_combo = combo
    return best, best_combo

async def ask_player_bet(channel, author, max_amount, prompt):
    await channel.send(f"{prompt} (escribe un número entre 0 y {max_amount} para apostar, o 'fold' para retirarte)")
    try:
        msg = await bot.wait_for('message', timeout=30.0, check=lambda m: m.author == author and m.channel == channel)
    except Exception:
        await channel.send("Tiempo agotado. Se considera check (0).")
        return 0, False  # amount, folded

    txt = msg.content.strip().lower()
    if txt in ('fold','retirarse','f'):
        return 0, True
    try:
        amt = int(txt)
        if amt < 0:
            amt = 0
        if amt > max_amount:
            amt = max_amount
        return amt, False
    except ValueError:
        await channel.send("Entrada inválida, tomo 0 (check).")
        return 0, False

def bot_decide_call_or_fold(bet_amount, bot_chips):
    # estrategia simple: si el bot tiene chips, llama; si la apuesta es alta (> bot_chips*0.5) tiene 20% de fold
    if bet_amount == 0:
        return 'check'
    if bet_amount > bot_chips:
        return 'fold' if random.random() < 0.2 else 'call'
    if bet_amount > bot_chips * 0.5:
        return 'fold' if random.random() < 0.2 else 'call'
    return 'call'

async def jugar_poker(message):
    channel = message.channel
    author = message.author
    session = get_session(author.id, 'poker')

    while True:
        # preparar
        deck = crear_mazo()
        random.shuffle(deck)
        player_hand = [deck.pop() for _ in range(2)]
        bot_hand = [deck.pop() for _ in range(2)]
        community = [deck.pop() for _ in range(5)]  # 5 comunitarias, se muestran progresivamente

        player_chips = 50
        bot_chips = 50
        pot = 0

        # mostrar inicio
        await channel.send("Se inicia mano de Poker (Texas Hold'em simplificado).")
        await channel.send(f"Tus cartas: {hand_to_string(player_hand)}")
        await channel.send("Cartas del bot: ?? ??")
        await channel.send("Cartas comunitarias: [X] [X] [X] [X] [X]")

        # Ronda 1 - preflop (apuestas)
        await channel.send(f"Ronda 1 - Apuestas iniciales. Fichas: tú={player_chips}, bot={bot_chips}, pote={pot}")
        bet, folded = await ask_player_bet(channel, author, player_chips, "¿Cuánto apuestas ahora (preflop)?")
        if folded:
            await channel.send("Te retiraste. El bot gana la mano.")
            session['losses'] += 1
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue

        # procesar apuesta del jugador
        player_chips -= bet
        pot += bet

        # decisión del bot
        bot_action = bot_decide_call_or_fold(bet, bot_chips)
        if bot_action == 'fold' and bet > 0:
            await channel.send("El bot se retira. ¡Ganaste la mano!")
            session['wins'] += 1
            # jugador recupera su apuesta + pote
            player_chips += pot
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        elif bot_action == 'call':
            call_amt = min(bet, bot_chips)
            bot_chips -= call_amt
            pot += call_amt
            await channel.send(f"El bot iguala tu apuesta con {call_amt} fichas. Pote ahora {pot}.")
        else:
            await channel.send("El bot hace check.")
        # Si bet == 0 y bot_action == 'check' entonces nadie puso fichas.

        # Mostrar flop
        await channel.send(f"Flop: {hand_to_string(community[:3])}")
        await channel.send(f"Fichas: tú={player_chips}, bot={bot_chips}, pote={pot}")

        # Ronda 2 - apuestas
        bet2, folded2 = await ask_player_bet(channel, author, player_chips, "Ronda 2 - ¿Cuánto apuestas (flop)?")
        if folded2:
            await channel.send("Te retiraste. El bot gana la mano.")
            session['losses'] += 1
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        player_chips -= bet2
        pot += bet2

        # bot respuesta
        bot_action = bot_decide_call_or_fold(bet2, bot_chips)
        if bot_action == 'fold' and bet2 > 0:
            await channel.send("El bot se retira. ¡Ganaste la mano!")
            session['wins'] += 1
            player_chips += pot
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        elif bot_action == 'call':
            call_amt = min(bet2, bot_chips)
            bot_chips -= call_amt
            pot += call_amt
            await channel.send(f"El bot iguala con {call_amt}. Pote {pot}.")
        else:
            await channel.send("El bot hace check.")

        # Mostrar turn
        await channel.send(f"Turn: {hand_to_string(community[:4])}")
        await channel.send(f"Fichas: tú={player_chips}, bot={bot_chips}, pote={pot}")

        # Ronda 3 - apuestas (river después)
        bet3, folded3 = await ask_player_bet(channel, author, player_chips, "Ronda 3 - ¿Cuánto apuestas (turn)?")
        if folded3:
            await channel.send("Te retiraste. El bot gana la mano.")
            session['losses'] += 1
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        player_chips -= bet3
        pot += bet3

        bot_action = bot_decide_call_or_fold(bet3, bot_chips)
        if bot_action == 'fold' and bet3 > 0:
            await channel.send("El bot se retira. ¡Ganaste la mano!")
            session['wins'] += 1
            player_chips += pot
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        elif bot_action == 'call':
            call_amt = min(bet3, bot_chips)
            bot_chips -= call_amt
            pot += call_amt
            await channel.send(f"El bot iguala con {call_amt}. Pote {pot}.")
        else:
            await channel.send("El bot hace check.")

        # Mostrar river
        await channel.send(f"River: {hand_to_string(community[:5])}")
        await channel.send(f"Fichas antes del showdown: tú={player_chips}, bot={bot_chips}, pote={pot}")

        # Última ronda de apuestas opcional (para simplicidad, permitimos una última apuesta)
        bet4, folded4 = await ask_player_bet(channel, author, player_chips, "Última ronda - ¿Cuánto apuestas antes del showdown?")
        if folded4:
            await channel.send("Te retiraste. El bot gana la mano.")
            session['losses'] += 1
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        player_chips -= bet4
        pot += bet4

        bot_action = bot_decide_call_or_fold(bet4, bot_chips)
        if bot_action == 'fold' and bet4 > 0:
            await channel.send("El bot se retira. ¡Ganaste la mano!")
            session['wins'] += 1
            player_chips += pot
            again = await preguntar_replay(channel, author, 'poker')
            if not again:
                return
            else:
                continue
        elif bot_action == 'call':
            call_amt = min(bet4, bot_chips)
            bot_chips -= call_amt
            pot += call_amt
            await channel.send(f"El bot iguala con {call_amt}. Pote final {pot}.")
        else:
            await channel.send("El bot hace check.")

        # Showdown - mostrar manos y decidir
        await channel.send(f"Showdown! Tus cartas: {hand_to_string(player_hand)} — Bot: {hand_to_string(bot_hand)}")
        player_best, player_combo = best_hand_rank(player_hand + community)
        bot_best, bot_combo = best_hand_rank(bot_hand + community)

        rank_names = {8:"Straight Flush",7:"Four of a Kind",6:"Full House",5:"Flush",4:"Straight",3:"Three of a Kind",2:"Two Pair",1:"One Pair",0:"High Card"}
        await channel.send(f"Tu mejor mano: {rank_names[player_best[0]]} ({hand_to_string(player_combo)})")
        await channel.send(f"Mejor mano del bot: {rank_names[bot_best[0]]} ({hand_to_string(bot_combo)})")

        if player_best > bot_best:
            await channel.send(f"¡Ganaste el pote de {pot} fichas, {author.mention}!")
            session['wins'] += 1
            player_chips += pot
        elif player_best < bot_best:
            await channel.send(f"El bot gana el pote de {pot} fichas.")
            session['losses'] += 1
            bot_chips += pot
        else:
            await channel.send("Empate. El pote se divide.")
            session['ties'] += 1
            split = pot // 2
            player_chips += split
            bot_chips += pot - split

        again = await preguntar_replay(channel, author, 'poker')
        if not again:
            return



bot.run("MTQzNTM5ODg3MzAyMjU5OTE2OQ.GUUE8N.vK7fKGv0BVM4vjYkqoOYc950OumFv_3xfUoV0g")