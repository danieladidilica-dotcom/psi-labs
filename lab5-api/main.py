from fastapi import FastAPI, Depends, Query, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from typing import Literal

app = FastAPI(title='Personal Investment Dashboard', version='1.0.0')
security = HTTPBearer(auto_error=False)
class Error(BaseModel):
    code: str
    message: str
class Stock(BaseModel):
    stockId: str
    symbol: str
    name: str
    exchange: str
    currency: str
    active: bool
class Price(BaseModel):
    stockId: str
    price: float | None
    providerTime: str | None
    freshness: Literal['delayed','stale','unavailable','closed']
class Point(BaseModel):
    date: str
    close: float
class History(BaseModel):
    stockId: str
    days: int
    points: list[Point]
    complete: bool
class Page(BaseModel):
    items: list[Stock]
    nextPage: int | None
class AddStock(BaseModel):
    model_config = ConfigDict(extra='forbid')
    stockId: str
class Change(BaseModel):
    stockId: str
    added: bool

sample = Stock(stockId='NASDAQ:AAPL',symbol='AAPL',name='Apple Inc.',exchange='NASDAQ',currency='USD',active=True)
errors = {n:{'model':Error,'description':msg,'content':{'application/json':{'example':{'code':str(n),'message':msg}}}} for n,msg in [(400,'Date invalide'),(401,'Autentificare necesara'),(403,'Acces interzis'),(404,'Actiune inexistenta'),(429,'Limita depasita'),(503,'Temporar indisponibil')]}
errors[429]['headers']={'Retry-After':{'schema':{'type':'integer'},'description':'Secunde de asteptare'}}
@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return JSONResponse(status_code=exc.status_code,content={'code':str(exc.status_code),'message':str(exc.detail)},headers=exc.headers)
@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse(status_code=400,content={'code':'400','message':'Date invalide'})
def owner(auth: HTTPAuthorizationCredentials | None = Depends(security)):
    # STUB: tokenuri demonstrative, nu autentificare reala
    if not auth or auth.credentials not in ('demo-a','demo-b'):
        raise HTTPException(401,'Autentificare necesara')
    return auth.credentials

def stock(stockId: str):
    if stockId != sample.stockId: raise HTTPException(404,'Actiune inexistenta')
    return sample

def page(items, page, size):
    start=(page-1)*size
    return Page(items=items[start:start+size],nextPage=page+1 if start+size<len(items) else None)

examples={'200':{'content':{'application/json':{'examples':{'filtered':{'value':{'items':[sample.model_dump()],'nextPage':None}},'empty':{'value':{'items':[],'nextPage':None}}}}}}}
@app.get('/api/v1/stocks',response_model=Page,responses={**errors,**examples})
def stocks(view: Literal['overview','trending']='overview', q: str=Query('',max_length=80), exchange: Literal['NASDAQ','NYSE']|None=None, pageNumber: int=Query(1,ge=1), pageSize: int=Query(20,ge=1,le=100), user=Depends(owner)):
    # STUB: un singur instrument; clasamentul real necesita doua inchideri valide
    items=[sample] if q.lower() in sample.name.lower() or q.lower() in sample.symbol.lower() else []
    if exchange and exchange!=sample.exchange: items=[]
    return page(items,pageNumber,pageSize)
@app.get('/api/v1/stocks/{stockId}',response_model=Stock,responses=errors)
def detail(stockId:str,user=Depends(owner)): return stock(stockId)
@app.get('/api/v1/stocks/{stockId}/price',response_model=Price,responses=errors)
def price(stockId:str,user=Depends(owner)):
    stock(stockId)
    return Price(stockId=stockId,price=None,providerTime=None,freshness='unavailable')
@app.get('/api/v1/stocks/{stockId}/history',response_model=History,responses=errors)
def history(stockId:str,days:Literal['30','90','365']='30',user=Depends(owner)):
    stock(stockId)
    return History(stockId=stockId,days=int(days),points=[],complete=False)
# STUB: memorie pentru demonstratie, in productie User Data Store
watchlists:dict[str,set[str]]={}
@app.get('/api/v1/watchlist',response_model=Page,responses={**errors,**examples})
def watchlist(pageNumber:int=Query(1,ge=1),pageSize:int=Query(20,ge=1,le=100),user=Depends(owner)):
    return page([sample] if sample.stockId in watchlists.get(user,set()) else [],pageNumber,pageSize)
@app.post('/api/v1/watchlist',response_model=Change,responses=errors)
def add(body:AddStock,user=Depends(owner)):
    stock(body.stockId)
    watchlists.setdefault(user,set()).add(body.stockId)
    return Change(stockId=body.stockId,added=True)
@app.delete('/api/v1/watchlist/{stockId}',response_model=Change,responses=errors)
def remove(stockId:str,user=Depends(owner)):
    stock(stockId)
    watchlists.setdefault(user,set()).discard(stockId)
    return Change(stockId=stockId,added=False)
# Contractul foloseste 400, nu raspunsul implicit 422.
from fastapi.openapi.utils import get_openapi
def schema():
    if app.openapi_schema: return app.openapi_schema
    s=get_openapi(title=app.title,version=app.version,routes=app.routes)
    for path in s['paths'].values():
        for op in path.values(): op.get('responses',{}).pop('422',None)
    app.openapi_schema=s
    return s
app.openapi=schema
