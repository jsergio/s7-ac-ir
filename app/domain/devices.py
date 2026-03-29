import json
import tinytuya
from app.loader import load_state, save_state


class S7Connector:
    """Conexão persistente Tuya — UMA instância, UM socket, assim como no s7-ac-ir original."""
    def __init__(self, config):
        self.config = config
        self.d = tinytuya.OutletDevice(
            dev_id=config["id"],
            address=config["ip"],
            local_key=config["key"],
            version=config.get("version", 3.4)
        )
        self.d.set_socketTimeout(3)
        print(f"[*] {self.__class__.__name__} inicializado. Key: {config['key'][:4]}***")

    def reconectar(self):
        """Recria o device (útil se o IP mudar ou socket morrer)."""
        self.d = tinytuya.OutletDevice(
            dev_id=self.config["id"],
            address=self.config["ip"],
            local_key=self.config["key"],
            version=self.config.get("version", 3.4)
        )
        self.d.set_socketTimeout(3)


class TomadaSmart(S7Connector):
    def __init__(self, config, state_key):
        super().__init__(config)
        self.state_key = state_key
        state = load_state()
        self.ligado = state.get(self.state_key, False)

    def toggle(self):
        try:
            status = self.d.status().get("dps", {}).get("1")
        except Exception:
            status = self.ligado

        try:
            if status:
                self.d.turn_off(switch=1)
            else:
                self.d.turn_on(switch=1)
        except Exception as e:
            # Socket morreu — reconecta e tenta 1x
            print(f"⚠️ {self.state_key}: reconectando...")
            self.reconectar()
            try:
                if status:
                    self.d.turn_off(switch=1)
                else:
                    self.d.turn_on(switch=1)
            except Exception:
                print(f"❌ {self.state_key}: falha após reconexão")

        self.ligado = not status if isinstance(status, bool) else not self.ligado
        save_state({self.state_key: self.ligado})
        return self.ligado

    def get_status(self):
        try:
            status = self.d.status().get("dps", {}).get("1")
            if isinstance(status, bool):
                self.ligado = status
                save_state({self.state_key: self.ligado})
        except Exception:
            pass
        return self.ligado


class ControleAC(S7Connector):
    def __init__(self, config):
        super().__init__(config)
        self.ir_head = config["ir_head"]
        self.dp_index_ir = str(config["dp_index_ir"])

        state = load_state()
        self.ligado = state.get("ac_ligado", False)
        self.temperatura_atual = state.get("ac_temperatura", 22)
        self._ultima_temp_interna = "offline"

        self.CODIGOS_IR = {
            "desligar": "001$%003828C600080840BF@^",
            "cool": {
                18: "001$%008028C60008087F900C848008000000047E@^",
                19: "001$%008028C60008087F900C8C80080000000476@^",
                20: "001$%008028C60008087F900C828008000000047A@^",
                21: "001$%008028C60008087F900C8A80080000000472@^",
                22: "001$%008028C60008087F900C868008000000047C@^",
                23: "001$%008028C60008087F900C8E80080000000474@^",
                24: "001$%008028C60008087F900C868008000000047C@^"
            }
        }

    def enviar_ir(self, key1, acao="SINAL"):
        try:
            comando_dict = {
                "control": "send_ir",
                "head": self.ir_head,
                "key1": key1,
                "type": 0,
                "delay": 300,
            }
            comando_json = json.dumps(comando_dict)
            payload = self.d.generate_payload(
                tinytuya.CONTROL, {self.dp_index_ir: comando_json}
            )
            print(f"📡 Enviando {acao}...")
            resposta = self.d.send(payload)
            print(f"📤 Resposta do Hub: {resposta}")
            if isinstance(resposta, dict) and 'Error' in resposta:
                # Reconecta e tenta 1 vez
                print(f"⚠️ Reconectando Hub AC...")
                self.reconectar()
                payload = self.d.generate_payload(
                    tinytuya.CONTROL, {self.dp_index_ir: comando_json}
                )
                resposta = self.d.send(payload)
                print(f"📤 Retry: {resposta}")
                if isinstance(resposta, dict) and 'Error' in resposta:
                    print(f"❌ Hub AC ({self.d.address}): {resposta.get('Error')}")
                    return False
            return True
        except Exception as e:
            print(f"❌ Erro IR: {e}")
            return False

    def ligar_desligar(self):
        if self.ligado:
            self.enviar_ir(self.CODIGOS_IR["desligar"], "DESLIGAR")
            self.ligado = False
        else:
            self.enviar_ir(self.CODIGOS_IR["cool"][self.temperatura_atual], f"LIGAR ({self.temperatura_atual}°C)")
            self.ligado = True
        save_state({"ac_ligado": self.ligado, "ac_temperatura": self.temperatura_atual})
        return self.ligado

    def temp_up(self):
        if self.temperatura_atual < 24:
            self.temperatura_atual += 1
            sucesso = self.enviar_ir(self.CODIGOS_IR["cool"][self.temperatura_atual], f"TEMP UP ({self.temperatura_atual}°C)")
            save_state({"ac_temperatura": self.temperatura_atual})
            return sucesso
        return False

    def temp_down(self):
        if self.temperatura_atual > 18:
            self.temperatura_atual -= 1
            sucesso = self.enviar_ir(self.CODIGOS_IR["cool"][self.temperatura_atual], f"TEMP DOWN ({self.temperatura_atual}°C)")
            save_state({"ac_temperatura": self.temperatura_atual})
            return sucesso
        return False

    def atualizar_status_background(self):
        """Chamado pelo poller a cada 15s — usa conexão PRÓPRIA, não interfere com self.d."""
        # Hot-Reload de IP
        try:
            from app.loader import load_settings
            cfg = load_settings()
            novo_ip = cfg.get("ac", {}).get("ip")
            if novo_ip and novo_ip != self.config["ip"]:
                self.config["ip"] = novo_ip
                self.reconectar()
                print(f"🔄 Hub AC IP atualizado para {novo_ip}")
        except Exception:
            pass

        # Lê temperatura com device DEDICADO (não usa self.d)
        try:
            d_poller = tinytuya.OutletDevice(
                dev_id=self.config["id"],
                address=self.config["ip"],
                local_key=self.config["key"],
                version=self.config.get("version", 3.4)
            )
            d_poller.set_socketTimeout(3)
            dados = d_poller.status()

            if dados is None or (isinstance(dados, dict) and 'Error' in dados):
                self._ultima_temp_interna = "offline"
                return

            temp_ambiente = dados.get("dps", {}).get("1") or dados.get("dps", {}).get("101")
            if temp_ambiente:
                valor = float(temp_ambiente)
                if valor > 100:
                    valor = valor / 10
                self._ultima_temp_interna = round(valor, 1)
            else:
                self._ultima_temp_interna = "--"
        except Exception:
            self._ultima_temp_interna = "offline"

    def obter_temperatura_ambiente(self):
        return self._ultima_temp_interna