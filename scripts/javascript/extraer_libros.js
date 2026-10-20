// =====================================================================
// Robot: buscar_precios_web  |  Comando: Execute JS (navegador)
// Extrae TODOS los libros de la pagina actual de books.toscrape.com de una vez
// y devuelve un texto JSON: [{"titulo": "...", "precio": 51.77, "disponible": "In stock"}, ...]
// Guarde el resultado en una variable (ej.: libros_pagina).
// Si su version de Rocketbot no acepta "return", borre la palabra
// "return" de la ultima linea y deje solo la expresion.
// =====================================================================
var libros = Array.prototype.map.call(
  document.querySelectorAll("article.product_pod"),
  function (item) {
    var enlace = item.querySelector("h3 a");
    var precio = item.querySelector(".price_color").textContent;
    var disp = item.querySelector(".availability").textContent;
    return {
      titulo: enlace.getAttribute("title"),               // titulo completo (el texto visible viene cortado)
      precio: parseFloat(precio.replace(/[^0-9.]/g, "")), // "£51.77" -> 51.77
      disponible: disp.replace(/\s+/g, " ").trim()
    };
  }
);
return JSON.stringify(libros);
