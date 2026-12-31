from .domain import validate, KEYS

def demo(language='EN', currency='USD'):
    pl=language=='PL'
    p=dict(estimate_id='DEMO-HOTEL-001',revision='01',language=language,currency=currency,date='2027-01-04',valid_until='2027-02-04',contractor='Northstar Works (fictional)',contractor_address='10 Sample Lane',client='Aster Hotel (fictional)',project_name='Modernizacja hotelu Aster' if pl else 'Aster Boutique Hotel Renovation',location='Demo City',markup_pct=25,discount_pct=10,tax_pct=20,brand_color='#147D78',scope='Modernizacja recepcji, pokoi i oświetlenia.' if pl else 'Refresh the reception, guestrooms and lighting.',exclusions='Bez robót konstrukcyjnych i wyposażenia ruchomego.' if pl else 'Structural works and movable furniture excluded.',terms='Oferta demonstracyjna, bez skutków prawnych. Stawki fikcyjne.' if pl else 'Demonstration only; no contractual effect. All prices are fictional.')
    data=[('PRE-01','Preparation','Protection and site preparation','lot',1,220,780,50),('PRE-02','Preparation','Removal of existing flooring','m²',180,4,9,1),('FIN-01','Finishes','Wall preparation and painting','m²',250,5,7,0),('FIN-02','Finishes','Engineered flooring','m²',100,32,13,0),('FIN-03','Finishes','Reception feature wall','m²',25,70,30,8),('ELE-01','Electrical','LED light fixtures','pcs',20,50,25,0),('ELE-02','Electrical','Socket replacement','pcs',30,14,12,2),('ELE-03','Electrical','Lighting controls','lot',1,450,300,50),('FIN-04','Finishes','Guestroom skirting','m',120,12,6,1),('FIN-05','Finishes','Door refinishing','pcs',12,38,62,5),('HND-01','Handover','Final cleanup','lot',1,100,540,80),('HND-02','Handover','Inspection and handover','lot',1,0,350,50)]
    if pl:
        cats={'Preparation':'Przygotowanie','Finishes':'Wykończenie','Electrical':'Instalacje elektryczne','Handover':'Odbiór'}
        desc=['Zabezpieczenie i przygotowanie terenu','Demontaż istniejącej podłogi','Przygotowanie i malowanie ścian','Podłoga warstwowa','Ściana dekoracyjna recepcji','Oprawy LED','Wymiana gniazd','Sterowanie oświetleniem','Listwy przypodłogowe','Renowacja drzwi','Sprzątanie końcowe','Przegląd i odbiór']
        data=[(a,cats[b],desc[i],{'pcs':'szt.','lot':'kpl.'}.get(c,c),*rest) for i,(a,b,_,c,*rest) in enumerate(data)]
    records=[(i+2,dict(zip(KEYS,row))) for i,row in enumerate(data)]
    names=['Przygotowanie','Wykończenie','Odbiór'] if pl else ['Site preparation','Finishes complete','Handover']
    stages=[(i+1,dict(name=n,due=date,share=s)) for i,(n,date,s) in enumerate(zip(names,['2027-02-15','2027-03-15','2027-04-15'],[30,40,30]))]
    return validate(p,records,stages)
