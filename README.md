# Alerta de Nível Baixo de Reservatório

Monitor de nível de reservatório com alerta via Telegram usando NodeMCU (ESP8266) e MicroPython.

## Como funciona

Um sensor de nível de água é conectado ao pino D5 (GPIO14) do NodeMCU. O código verifica o estado do sensor a cada 2 segundos e envia uma mensagem no Telegram apenas quando o estado muda:

| Estado do pino | Situação | Ação |
|---|---|---|
| HIGH (1) | Sem água — nível baixo | ⚠️ Alerta no Telegram + LED aceso |
| LOW (0) | Com água — nível normal | ✅ Confirmação no Telegram + LED apagado |

## Hardware necessário

- NodeMCU ESP8266
- Sensor de nível de água (boia magnética, sensor de contato ou similar)
- Resistor 10 kΩ (pull-up externo)
- Jumpers e protoboard
- Cabo Micro-USB

## Montagem do circuito

Consulte o arquivo [diagrama.png](diagrama.png) para o esquema completo de ligações.

Resumo das conexões:

```
Sensor (terminal 1) → D5 (GPIO14) do NodeMCU
Sensor (terminal 2) → GND do NodeMCU
Resistor 10 kΩ      → entre D5 e 3.3V (pull-up)
LED                 → onboard (D4/GPIO2), já integrado ao NodeMCU
```

## Instalando o MicroPython no NodeMCU

### 1. Instalar o driver USB

O NodeMCU usa o chip CH340 ou CP2102. Instale o driver correspondente ao seu modelo:

- **CH340:** [driver CH340](https://www.wch-ic.com/downloads/CH341SER_EXE.html)
- **CP2102:** [driver CP210x](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)

Após instalar, conecte o NodeMCU via USB e verifique se uma porta COM aparece no Gerenciador de Dispositivos (Windows) ou em `/dev/ttyUSB*` (Linux/macOS).

### 2. Baixar o firmware MicroPython

Acesse [micropython.org/download/ESP8266_GENERIC](https://micropython.org/download/ESP8266_GENERIC/) e baixe o arquivo `.bin` mais recente.

### 3. Instalar o esptool

```bash
pip install esptool
```

### 4. Apagar a memória flash do NodeMCU

Substitua `COM3` pela porta correta (ex.: `/dev/ttyUSB0` no Linux/macOS):

```bash
esptool.py --port COM3 erase_flash
```

### 5. Gravar o firmware

```bash
esptool.py --port COM3 --baud 115200 write_flash --flash_size=detect 0 ESP8266_GENERIC-*.bin
```

> Substitua `ESP8266_GENERIC-*.bin` pelo nome exato do arquivo baixado.

Após a gravação, o NodeMCU reiniciará com o MicroPython instalado.

---

## Configuração do Bot Telegram

### 1. Criar o bot no BotFather

1. Abra o Telegram e busque por **@BotFather** (perfil verificado com selo azul)
2. Inicie a conversa clicando em **Start**
3. Envie o comando `/newbot`
4. O BotFather pedirá um **nome de exibição** para o bot — pode ser qualquer texto, ex.: `Alerta Reservatório`
5. Em seguida pedirá um **username** (nome de usuário único no Telegram):
   - Deve terminar com `bot`, ex.: `alerta_reservatorio_bot`
   - Só letras, números e underscore são permitidos
6. Após confirmar, o BotFather responderá com o **token** no formato:
   ```
   123456789:ABCdefGhIJKlmNoPQRstUVwxYZ
   ```
   Guarde esse token — ele será usado no `config.py`

> **Opcional:** você pode personalizar o bot com outros comandos do BotFather:
> - `/setdescription` — define uma descrição exibida antes de iniciar a conversa
> - `/setuserpic` — define a foto de perfil do bot

### 2. Obter o chat_id

1. Procure pelo username do bot que você criou no Telegram e clique em **Start** para iniciar a conversa
2. Envie qualquer mensagem para o bot (ex.: `oi`)
3. Abra o link abaixo no navegador, substituindo `SEU_TOKEN` pelo token obtido:
   ```
   https://api.telegram.org/botSEU_TOKEN/getUpdates
   ```
4. No JSON retornado, localize o campo `"id"` dentro de `"chat"` — esse é o seu `chat_id`:
   ```json
   "chat": { "id": 123456789, ... }
   ```

> **Alternativa mais simples:** procure por **@userinfobot** no Telegram, inicie a conversa e envie qualquer mensagem — ele responderá diretamente com o seu `Id`.

## Configuração do código

Edite as quatro variáveis no início do arquivo [codigo.py](codigo.py):

```python
WIFI_SSID     = 'SEU_WIFI'         # Nome da sua rede Wi-Fi
WIFI_PASSWORD = 'SUA_SENHA'        # Senha da sua rede Wi-Fi
token         = 'SEU_TOKEN_DO_BOT' # Token fornecido pelo BotFather
chat_id       = 'SEU_CHAT_ID'      # Seu ID obtido via @userinfobot
```

## Gravando o código no NodeMCU

### Opção A — Thonny IDE (recomendado para iniciantes)

1. Instale o [Thonny](https://thonny.org/)
2. Conecte o NodeMCU via USB
3. No Thonny: **Executar → Selecionar interpretador → MicroPython (ESP8266)** e escolha a porta COM correta
4. Caso o MicroPython ainda não esteja instalado no NodeMCU, vá em **Executar → Instalar MicroPython** e siga as instruções
5. Abra o arquivo `codigo.py` no Thonny
6. Clique em **Arquivo → Salvar como...**, selecione **Dispositivo MicroPython** e salve com o nome `main.py`
7. O NodeMCU executará o código automaticamente a cada reinicialização

### Opção B — mpremote (linha de comando)

1. Instale o mpremote:
   ```bash
   pip install mpremote
   ```
2. Envie os arquivos para o NodeMCU (substitua `COM3` pela porta correta):
   ```bash
   mpremote connect COM3 cp config.py :
   mpremote connect COM3 cp codigo.py :main.py
   ```
3. Reinicie o NodeMCU

> **Dica:** no Linux/macOS a porta costuma ser `/dev/ttyUSB0` ou `/dev/tty.usbserial-*`. O `:` no destino indica a raiz do sistema de arquivos do dispositivo.

## Verificação

1. Abra o monitor serial no Thonny (ou via `mpremote connect COM3`), aperte o botão RST e observe os logs de conexão Wi-Fi e leituras do sensor
2. Simule o acionamento do sensor manualmente (conecte e desconecte o pino D5 ao GND) e verifique:
   - O LED onboard acende/apaga conforme o estado
   - A mensagem chega no Telegram apenas na mudança de estado
