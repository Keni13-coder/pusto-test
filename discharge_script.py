import os

import pandas as pd
from sqlalchemy import create_engine, text
from loguru import logger

from config import settings


DATABASE_URL = settings.postgres_url.replace("+asyncpg", "+psycopg2")
engine = create_engine(DATABASE_URL)

# SQL-запрос для получения нужных данных
QUERY = text("""
    SELECT 
        p.player_id AS player_id,
        l.title AS level_title,
        pl.is_completed AS is_completed,
        pr.title AS prize_title
    FROM playerlevel pl
    JOIN player p ON pl.player_id = p.id
    JOIN level l ON pl.level_id = l.id
    LEFT JOIN levelprize lp ON lp.level_id = l.id
    LEFT JOIN prize pr ON lp.prize_id = pr.id
""")

# Путь к выходному CSV
OUTPUT_CSV = "player_levels_prizes.csv"

def export_to_csv_in_chunks(query, engine, output_path: str, chunk_size: int = 10_000):
    """
    Экспортирует данные из БД в CSV по частям с логированием.
    """
    logger.info("Начало экспорта данных в CSV...")
    
    # Удаляем файл, если он уже существует
    if os.path.exists(output_path):
        try:
            os.remove(output_path)
            logger.debug(f"Удален существующий файл: {output_path}")
        except OSError as e:
            logger.error(f"Не удалось удалить существующий файл {output_path}: {e}")
            raise

    first_chunk = True
    total_rows_written = 0

    try:
        with engine.connect() as conn:
            logger.info("Подключение к базе данных установлено.")
            
            chunk_number = 0
            for chunk in pd.read_sql(query, conn, chunksize=chunk_size):
                chunk_number += 1
                rows_in_chunk = len(chunk)
                total_rows_written += rows_in_chunk
                
                # Добавляем заголовки только для первого чанка
                chunk.to_csv(
                    output_path,
                    mode='a',
                    header=first_chunk,
                    index=False,
                    encoding='utf-8'
                )
                first_chunk = False
                
                logger.debug(f"Записан чанк {chunk_number} ({rows_in_chunk} строк). Промежуточный итог: {total_rows_written} строк.")

        logger.success(f"Экспорт завершен. Всего записей: {total_rows_written}. Файл: {output_path}")
        
    except Exception as e:
        logger.error(f"Ошибка при экспорте данных: {e}")
        raise  # Передаем исключение дальше, чтобы вызывающая сторона могла обработать

# Запуск экспорта
if __name__ == "__main__":
    try:
        export_to_csv_in_chunks(QUERY, engine, OUTPUT_CSV)
    except Exception as e:
        logger.critical(f"Критическая ошибка в процессе экспорта: {e}")
        exit(1)