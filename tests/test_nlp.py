from src.nlp import classify_sentiment


def test_sentimento_positivo():
    assert classify_sentiment("excelente qualidade adorei") == (3, "pos")


def test_sentimento_negativo():
    assert classify_sentiment("pessimo produto quebrou") == (3, "neg")


def test_empate_resulta_neutro():
    assert classify_sentiment("excelente mas quebrou") == (3, "neu")


def test_sem_palavras_do_lexico_resulta_neutro():
    assert classify_sentiment("produto chegou ontem") == (3, "neu")


def test_contagem_de_tokens():
    assert classify_sentiment("muito bom produto") [0] == 3


def test_texto_vazio():
    assert classify_sentiment("") == (0, "neu")
