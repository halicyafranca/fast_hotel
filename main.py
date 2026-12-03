import logging

from fastapi import FastAPI, HTTPException, Path, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql
from schemas import PetEntrada, TutorEntrada

app = FastAPI(title="API de Pets — Projeto Integrador II")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "tutorId": pet["tutorId"],
    }
def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
    
    }
@app.get("/pets")
def listar_pets():
    sql = "SELECT id, nome, especie, tutorId FROM pets ORDER BY id"
    pets = executar_sql(sql)

    return {
        "dados": [representar_pet(pet) for pet in pets],
        "didatica": {"sql": sql, "parametros": []},
    }
@app.get("/tutores")
def listar_tutores():
    sql = "SELECT id, nome, telefone  FROM tutores ORDER BY id"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "didatica": {"sql": sql, "parametros": []},
    }   
@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie, tutorId FROM pets WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": representar_pet(pets[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }
@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": representar_tutor(tutores[0]),
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }

@app.post("/pets", status_code=201)
def criar_pet(pet: PetEntrada, response: Response):
    sql = """
          INSERT INTO pets (nome, especie, tutorId)
          VALUES(%s, %s, %s)              
""".strip()

    parametros = (pet.nome, pet.especie, pet.tutorId)
    resultado = executar_sql(sql, parametros, escrita=True)
    pet_id =resultado["id_gerado"]

    response.headers["Location"] = f"/pets/{pet_id}"

    return {
        "dados": {
                "id": pet_id,
                "nome": pet.nome,
                "especie": pet.especie,
                "tutorId": pet.tutorId
                },
        "sintaxesql": {"sql": sql,
                       "parametros": [pet.nome, pet.especie, pet.tutorId],
                       }

    }

@app.put("/pets/{pet_id}")
def atualizar_pet(pet: PetEntrada, pet_id: int = Path(gt=0)):

    sql_select = "SELECT id FROM pets WHERE id = %s"
    parametros_select = (pet_id,)
    existentes = executar_sql(sql_select, parametros_select, escrita=False)


    if not existentes :
        raise HTTPException(status_code=404, detail="Pet não encontrado.")

    sql_update = """
     UPDATE pets
     SET nome = %s, especie = %s, tutorId = %s
     WHERE id = %s
     """.strip()

    parametros_update = (pet.nome, pet.especie, pet.tutorId, pet_id)

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select, escrita=False)

    if not atualizados:
        raise HTTPException(status_code=404, detail="Pet não encontrado após atualização")

    return{
        "dados":{
            "id": pet_id,
            "nome":pet.nome,
            "especie":pet.especie,
            "tutorId":pet.tutorId
        },
        "sintaxesql":{
            "sql":sql_update,
            "parametros":[pet.nome, pet.especie, pet.tutorId, pet_id],
        }
    }

@app.post("/tutores", status_code=201)
def criar_tutor(tutor: TutorEntrada, response: Response):
    sql = """
          INSERT INTO tutores (nome, telefone)
          VALUES(%s, %s)
""".strip()

    parametros = (tutor.nome, tutor.telefone)
    resultado = executar_sql(sql, parametros, escrita=True)
    tutor_id =resultado["id_gerado"]

    response.headers["Location"] = f"/tutores/{tutor_id}"

    return {
        "dados": {
                "id": tutor_id,
                "nome": tutor.nome,
                "telefone": tutor.telefone
                },
        "sintaxesql": {"sql": sql,
                       "parametros": [tutor.nome, tutor.telefone],
                       }

    }

@app.put("/tutores/{tutor_id}")
def atualizar_tutor(tutor: TutorEntrada, tutor_id: int = Path(gt=0)):

    sql_select = "SELECT id FROM tutores WHERE id = %s"
    parametros_select = (tutor_id,)
    existentes = executar_sql(sql_select, parametros_select, escrita=False)


    if not existentes :
        raise HTTPException(status_code=404, detail="Tutor não encontrado.")

    sql_update = """
     UPDATE tutores
     SET nome = %s, telefone = %s
     WHERE id = %s
     """.strip()

    parametros_update = (tutor.nome, tutor.telefone, tutor_id)

    executar_sql(sql_update, parametros_update, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select, escrita=False)

    if not atualizados:
        raise HTTPException(status_code=404, detail="Tutores não encontrado após atualização")

    return{
        "dados":{
            "id": tutor_id,
            "nome":tutor.nome,
            "telefone":tutor.telefone,
            
        },
        "sintaxesql":{
            "sql":sql_update,
            "parametros":[tutor.nome, tutor.telefone, tutor_id],
        }
    }

@app.delete("/pets/{pet_id}")
def excluir_pet(pet_id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"
    parametros = (pet_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": {
            "id": pet_id,
            "mensagem": "Pet excluído",
        },
        "didatica": {
            "sql": sql,
            "parametros": [pet_id],
        },
    }

@app.delete("/tutores/{tutor_id}")
def excluir_tutor(tutor_id: int = Path(gt=0)):
    sql = "DELETE FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": {
            "id": tutor_id,
            "mensagem": "Tutor excluído",
        },
        "didatica": {
            "sql": sql,
            "parametros": [tutor_id],
        },
    }