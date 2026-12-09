# Ativar React Bits Pro (requer licença e internet)

Este projeto React auxiliar fornece a ponte para os componentes **originais**, sem distribuir código proprietário nem incluir uma licença. A versão HTML mantém os efeitos nativos de pré-visualização até a compilação licenciada. A ponte não foi compilada/testada com os arquivos comerciais, pois a chave não foi fornecida.

1. Instale Node.js 22 LTS. Abra o terminal nesta pasta `pro-integration`.
2. Crie `.env.local` com `REACTBITS_LICENSE_KEY=...` (sua chave, nunca compartilhe ou publique). Exporte a mesma variável no terminal se o CLI solicitar. Não use o prefixo `VITE_`.
3. Execute `npm install`, depois `npx react-bits-pro init` conforme https://pro.reactbits.dev/docs/installation. O inicializador oficial deve acrescentar as duas registries e os cabeçalhos de autorização no `components.json`. Confirme que a chave está referenciada como variável, não em texto literal.
4. Execute:

```sh
npx shadcn@latest add @reactbits-starter/speeding-text-tw
npx shadcn@latest add @reactbits-starter/3d-text-reveal-tw
npx shadcn@latest add @reactbits-starter/vapor-type-tw
npm run build
```

A ponte `src/effects.jsx` procura as exportações dos componentes instalados dentro de `src/components` e aplica as propriedades documentadas. Se a versão adquirida usar outro nome de exportação ou caminho, ajuste o resolvedor antes de compilar. Verifique se o build gerou `../assets/pro/effects.js` e `style.css`. Ao abrir via `server.py`, as ilhas React são carregadas automaticamente. Os percentuais, títulos e Hero têm slots preparados; revise o comportamento visual antes de publicar. Para voltar à versão nativa, remova `assets/pro/`.

Os demais componentes licenciados solicitados (Neon Reveal, Ghost Type, Luminous Type, Blur Highlight) ainda precisam de instalação e integração/validação específicas. Não estão incluídos nem são declarados como originais nesta entrega. A versão atual mantém seus efeitos anteriores nativos. O WarpText aberto fornecido anteriormente permanece nos arquivos anteriores; o acabamento cromático atualmente ativo é CSS.

Referências: https://pro.reactbits.dev/docs/components/speeding-text , https://pro.reactbits.dev/docs/components/3d-text-reveal , https://pro.reactbits.dev/docs/components/vapor-type .

## V4.6
Instale também `npx shadcn@latest add @reactbits-starter/staggered-text-tw`. Os títulos da trajetória têm `data-pro-stagger`; a versão atual usa revelação nativa por palavras. O código StarBorder JSX/CSS fornecido pelo usuário está em `src/components/StarBorder/`. O site HTML usa a adaptação CSS nativa para preservar os handlers existentes; a montagem React dos botões requer integração e teste adicionais. Não inclui licença ou build proprietário.
