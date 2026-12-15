import {test,expect} from '@playwright/test';
function weather(){return {latitude:-23.515,longitude:-46.8,utc_offset_seconds:-10800,timezone:'America/Sao_Paulo',current_units:{temperature_2m:'°C',time:'unixtime'},current:{time:Math.floor(Date.now()/1000),temperature_2m:23.5,apparent_temperature:24,relative_humidity_2m:65,weather_code:3,is_day:1},daily:{time:[Math.floor(Date.now()/1000)],temperature_2m_max:[27],temperature_2m_min:[18]}};}
test('temperatura, fonte, mínima e máxima do dia',async({page})=>{
  await page.route('https://api.open-meteo.com/**',route=>route.fulfill({json:weather()}));
  await page.goto('/');const widget=page.getByLabel('Tempo no KM 18');
  await expect(widget).toContainText('23,5 °C');await widget.getByRole('button').first().click();
  await expect(widget).toContainText('Mínima do dia');await expect(widget).toContainText('18 °C');await expect(widget).toContainText('Máxima do dia');
  await expect(widget.getByRole('link',{name:'Fonte: Open-Meteo'})).toBeVisible();
});
test('erro do tempo não mostra temperatura fictícia e permite tentar novamente',async({page})=>{
  await page.route('https://api.open-meteo.com/**',route=>route.fulfill({status:503,body:'indisponível'}));
  await page.goto('/');const widget=page.getByLabel('Tempo no KM 18');await expect(widget).toContainText('Tempo indisponível');
  await widget.getByRole('button').first().click();await expect(widget).toContainText('Temperatura indisponível');
  await page.unroute('https://api.open-meteo.com/**');await page.route('https://api.open-meteo.com/**',route=>route.fulfill({json:weather()}));
  await widget.getByRole('button',{name:'Atualizar tempo'}).click();await expect(widget).toContainText('23,5 °C');
});
test('locais, busca de comércio, fonte e exploração do entorno',async({page},info)=>{
  await page.route('https://api.open-meteo.com/**',route=>route.fulfill({json:weather()}));
  await page.goto('/');await page.getByRole('button',{name:/Locais reais/}).click();
  const panel=page.getByRole('complementary',{name:'Locais reais do KM 18'});
  await panel.getByLabel('Tipo de local').selectOption('comercio');await panel.getByLabel('Buscar locais do bairro').fill('Swift');
  await panel.getByRole('button',{name:/Swift/}).click();const detail=panel.getByRole('region',{name:'Detalhes do local'});
  await expect(detail).toContainText('324');await expect(detail.getByRole('link',{name:'Cadastro original OSM'})).toHaveAttribute('href',/openstreetmap.org\/node\/10655322395/);
  await expect(detail.getByRole('link',{name:/Google Maps/})).toHaveAttribute('href',/api=1/);
  await expect(detail.getByRole('button',{name:'Ver no mapa'})).toBeEnabled();
  await detail.getByRole('button',{name:'Ver no mapa'}).click();
  await expect(page.getByRole('button',{name:'Consultar Swift',exact:true})).toHaveClass(/show-place-name/);
  await page.screenshot({path:`artifacts/${info.project.name}-places.png`,fullPage:true});
  await detail.getByRole('button',{name:'Explorar ao redor'}).click();await expect(page.locator('.tour-street')).toBeVisible({timeout:35000});
  await expect(panel).toHaveCount(0);await expect(page.getByLabel('Personagem em terceira pessoa')).toBeVisible();
  await page.screenshot({path:`artifacts/${info.project.name}-places-street.png`,fullPage:true});
});
test('falha no catálogo de locais mantém o mapa base e recupera',async({page})=>{
  await page.route('**/data/places.geojson',route=>route.fulfill({status:503,body:'indisponível'}));await page.goto('/');
  await page.getByRole('button',{name:/Locais reais/}).click();const panel=page.getByRole('complementary',{name:'Locais reais do KM 18'});
  await expect(panel).toContainText('HTTP 503');await expect(page.locator('.map-canvas')).toBeVisible();
  await page.unroute('**/data/places.geojson');await panel.getByRole('button',{name:'Recarregar locais'}).click();await expect(panel.getByLabel('Tipo de local')).toContainText('Todos os locais · 180');
});
