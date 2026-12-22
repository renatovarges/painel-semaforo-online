"""Junta as fontes de dia, estádio e horário: primeiro a CBF, depois o ge para o que faltar."""
import agenda_cbf
import agenda_ge


def buscar(rodada, ano):
    cbf = agenda_cbf.buscar(rodada, ano)
    ge = agenda_ge.buscar(rodada, ano) if (not cbf or not all(cbf.values())) else {}
    out = dict(ge)
    out.update({k: v for k, v in cbf.items() if v})
    return out


def slug_time(nome):
    return agenda_cbf.slug_time(nome)


numero_rodada = agenda_ge.numero_rodada
