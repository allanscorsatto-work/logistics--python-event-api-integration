from database.sqlserver import SqlServerDB, fetchall
from controller.simulafrete_controller import SimuleFreteController
from datetime import datetime

from utils.logger import configurar_logger
import json


def buscar_ocorrencias(cursor):
    query = """
    -- Query removida por conter informações proprietárias.

    SELECT
        invoice_number,
        event_code,
        event_date
    FROM logistics_events
    WHERE processed = 0
    
    """
    cursor.execute(query)
    return fetchall(cursor)

def inserir_controle(cursor, connection, ocorrencia):
    query = """
    INSERT INTO [CONTROLE].[dbo].[CONTROLE_OCO]
    (
        NrSeqControle,
        CdSequencia,
        CdEmpresa,
        CdInscricao,
        NrDoctoFiscal,
        NrSerie,
        DataGerado,
        NrNotaFiscal
    )
    SELECT 
        ?,  -- NrSeqControle
        ?,  -- CdSequencia
        ?,  -- CdEmpresa
        ?,  -- CdInscricao
        ?,  -- NrDoctoFiscal
        ?,  -- NrSerie
        GETDATE(),
        ?  -- NrNotaFiscal
    WHERE NOT EXISTS
    (
        SELECT 1 
        FROM [CONTROLE].[dbo].[CONTROLE_OCO] X
        WHERE X.CdEmpresa = ?
          AND X.NrSeqControle = ?
          AND X.CdSequencia = ?
          AND X.NrNotaFiscal = ?
    )
    """

    cursor.execute(
        query,
        ocorrencia["NrSeqControle"],
        ocorrencia["CdSequencia"],
        ocorrencia["CdEmpresa"],
        ocorrencia["CdInscricao"],
        ocorrencia["NrDoctoFiscal"],
        ocorrencia["NrSerie"],
        ocorrencia["notaFiscal"],

        # WHERE
        ocorrencia["CdEmpresa"],
        ocorrencia["NrSeqControle"],
        ocorrencia["CdSequencia"],
        ocorrencia["notaFiscal"],
    )

    connection.commit()
    

def main():
    logger = configurar_logger()
    print("Iniciando integracao SimuleFrete...")
    logger.info("Iniciando integracao SimuleFrete...")

    db = SqlServerDB()
    service = SimuleFreteController()

    ocorrencias = buscar_ocorrencias(db.cursor)

    if not ocorrencias: #Se não tem ocorrências cria o log
        print("Nenhuma ocorrencia localizada.")
        logger.info("Nenhuma ocorrencia localizada para envio.")
        return

    for ocorrencia in ocorrencias:
        try:
            logger.info(f"Iniciando envio NF {ocorrencia['notaFiscal']}")

            sucesso, retorno = service.enviar_ocorrencia(ocorrencia)

            if sucesso:
                logger.info(
                    f"SUCESSO | NF {ocorrencia['notaFiscal']} | Retorno: {json.dumps(retorno)}"
                )
                inserir_controle(db.cursor, db.connection, ocorrencia)


            else: #Trata se o retorno do cliente informar que a nota já está entregue no sistema dele
                retorno_json = retorno

                if isinstance(retorno, str):
                    try:
                        retorno_json = json.loads(retorno)
                    except:
                        retorno_json = {"errorMessage": retorno}

                mensagem = retorno_json.get("errorMessage", "").lower()

                if (
                    "já foi cadastrada" in mensagem
                    or "ja foi cadastrada" in mensagem
                    or "já possui ocorrência finalizadora" in mensagem
                    or "ja possui ocorrencia finalizadora" in mensagem
                ):
                    logger.warning(
                        f"OCORRENCIA IGNORADA (ja existente ou finalizada) | NF {ocorrencia['notaFiscal']} | Retorno: {mensagem}"
                    )

                    inserir_controle(db.cursor, db.connection, ocorrencia)

                else:
                    logger.error(
                        f"ERRO API | NF {ocorrencia['notaFiscal']} | Retorno: {retorno}"
                    )
                
        except Exception as e:
            logger.exception(
                f"EXCEPTION | NF {ocorrencia.get('notaFiscal')} | {str(e)}"
            )

if __name__ == "__main__":
    main()


