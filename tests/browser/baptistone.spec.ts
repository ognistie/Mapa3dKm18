import { test, expect } from "@playwright/test";

test("Baptistone abre no trecho longo e fornece referências da posição virtual",async({page})=>{
  test.setTimeout(100000)
  const errors:string[]=[]
  page.on("pageerror",error=>errors.push(error.message))
  const trees=page.waitForResponse("**/models/copas.glb")
  await page.goto("/")
  await page.getByLabel("Escolher rua do KM 18").selectOption({label:"Rua Alexandre Baptistone"})
  expect((await trees).ok()).toBe(true)
  await expect(page.locator("canvas[data-clip=Idle]")).toBeVisible({timeout:50000})
  await page.getByRole("button",{name:"Ajustes",exact:true}).click()
  const link=page.getByRole("link",{name:/Street View/})
  await expect(link).toHaveAttribute("href",/viewpoint=-23\.5305\d+,-46\.7974/)
  expect(new URL((await link.getAttribute("href"))!).searchParams.get("heading")).toBeTruthy()
  await expect(page.getByRole("link",{name:/Google Earth/})).toHaveAttribute("href",/earth.google.com\/web\/search\/-23\.5305/)
  expect(errors).toEqual([])
})
