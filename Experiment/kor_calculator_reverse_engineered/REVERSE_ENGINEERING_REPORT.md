# KOR Calculator — reverse engineering report

- Root: `<계산기>!E44`
- Direct dependency nodes: 23
- Recursive direct-reference nodes: 4605
- Formula nodes: 2179
- Direct edges: 226645

## Exact E44 formula

```excel
=IF(E6="물리",E33,E34)*Q50*(1+V32)*(1+V39)*(1+V44)*(1+V50)*(1+Z24)*(1+AD28)*(1+AH25)*(1+AL26)*(1+AL36)*(1+AL40)*(1+AP45)*(1+AT32)*($AB$7)*('<투력상수계산>'!$O$4)*(VLOOKUP($E$5,'<투력상수계산>'!$B$8:$O$67,14,0))*$AL$46*'<투력상수계산>'!$AA$52
```

## Direct dependencies

- `<계산기>!E6` — `=VLOOKUP('<계산기>'!E5,'<목록>'!R9:S69,2,0)`
- `<계산기>!E33` — `=E19`
- `<계산기>!E34` — `=E20`
- `<계산기>!Q50` — `=Q45*Q49+(1-Q45)`
- `<계산기>!V32` — `=(IF($E$6="물리",$E$19,$E$20)+V31)/IF($E$6="물리",$E$19,$E$20)-1`
- `<계산기>!V39` — `=V38`
- `<계산기>!V44` — `=IF(V43>$V$41,$V$41,V43)`
- `<계산기>!V50` — `=V48*'<고급 사용자 모드 계산기>'!$D$60`
- `<계산기>!Z24` — `=Z19+Z20+Z21+Z22+Z23`
- `<계산기>!AD28` — `=AD27`
- `<계산기>!AH25` — `0`
- `<계산기>!AL26` — `=(((1+AL24)*AL13 + (1+AL25)*AL14)/AL15 )-1`
- `<계산기>!AL36` — `0`
- `<계산기>!AL40` — `0`
- `<계산기>!AP45` — `=(1+AP19)*(1+AP20)*(1+AP21)*(1+AP22)*(1+AP23)*(1+AP24)*(1+AP25)*(1+AP26)*(1+AP27)*(1+AP28)*(1+AP29)*(1+AP30)*(1+AP31)*(1+AP32)*(1+AP33)*(1+AP34)*(1+AP35)*(1+AP36)*(1+AP37)*(1+AP38)*(1+AP39)*(1+AP41)*AP40*AP42*AP43-1`
- `<계산기>!AT32` — `=(AT25+1)*AT31-1`
- `<계산기>!AB7` — `=IF(AB5,AB4,1)*AB6 +1`
- `<투력상수계산>!O4` — `=Y4`
- `<계산기>!E5` — `='<Main>'!C6`
- `<투력상수계산>!B8` — `='<목록>'!D9`
- `<계산기>!AL46` — `=(((1+AL45+E25)/(1+E25))-1)*AJ45+1`
- `<투력상수계산>!AA52` — `=AB16*AB22*AB28*AB34*AB40`

## Main inputs used by the dependency closure

- `<Main>!AB67` — `=IF($C$2="한국어",TRUE(),FALSE())`
- `<Main>!C11` — `155757`
- `<Main>!C12` — `196688`
- `<Main>!C13` — `0`
- `<Main>!C14` — `0.615`
- `<Main>!C15` — `0.08`
- `<Main>!C17` — `0.88`
- `<Main>!C18` — `2.183`
- `<Main>!C19` — `0.6197`
- `<Main>!C2` — `English`
- `<Main>!C20` — `0.542`
- `<Main>!C21` — `1.515`
- `<Main>!C22` — `0.6729999999999999`
- `<Main>!C24` — `0.12`
- `<Main>!C25` — `0.28`
- `<Main>!C26` — `0.21`
- `<Main>!C27` — `0`
- `<Main>!C29` — `1.021`
- `<Main>!C30` — `1.371`
- `<Main>!C31` — `0.35`
- `<Main>!C32` — `0.35`
- `<Main>!C33` — `1.269`
- `<Main>!C34` — `0`
- `<Main>!C6` — `Bloody Queen`
- `<Main>!D21` — `Magical Attack Power Increase (%)`
- `<Main>!D22` — `All Skill Dmg Increase (%)`
- `<Main>!D23` — `Critical Damage (%)`
- `<Main>!D34` — `Yellow`
- `<Main>!D35` — `Yellow`
- `<Main>!E21` — `None`
- `<Main>!E22` — `None`
- `<Main>!E23` — `None`
- `<Main>!F18` — `Encourage Cooldown Decrease`
- `<Main>!F19` — `Encourage Cooldown Decrease`
- `<Main>!F21` — `None`
- `<Main>!F22` — `None`
- `<Main>!F23` — `None`
- `<Main>!G21` — `None`
- `<Main>!G22` — `None`
- `<Main>!G23` — `None`
- `<Main>!G25` — `Dogma`
- `<Main>!G26` — `Concerto`
- `<Main>!G28` — `Maestro Halo`
- `<Main>!G29` — `Baryon's Fur Ornament`
- `<Main>!G30` — `mirror world ring`
- `<Main>!G31` — `N/A`
- `<Main>!G32` — `Equipped`
- `<Main>!G34` — `5 Piece`
- `<Main>!G35` — `1 Piece or Not Equipped`
- `<Main>!H11` — `0.1`
- `<Main>!H12` — `0`
- `<Main>!H13` — `0`
- `<Main>!H14` — `0`
- `<Main>!H16` — `In Use`
- `<Main>!H17` — `Above`
- `<Main>!H18` — `0.15`
- `<Main>!H19` — `0.15`
- `<Main>!H21` — `0.05`
- `<Main>!H22` — `0.05`
- `<Main>!H23` — `0.05`
- `<Main>!I11` — `=VLOOKUP(C6,'<목록>'!D9:P69,2,0)`
- `<Main>!I12` — `=VLOOKUP(C6,'<목록>'!D9:P69,3,0)`
- `<Main>!I34` — `Orchestra Hall
(Doom Aporia)`
- `<Main>!I46` — `10`
- `<Main>!J17` — `Furniture Blessing (Enhanced)`
- `<Main>!J18` — `Heavenly Dessert Party`
- `<Main>!J19` — `Activated`
- `<Main>!J20` — `Fighter Potion`
- `<Main>!J21` — `Activated 2 (Party Crit, Phys, Mag. Atk 10%)`
- `<Main>!J22` — `N/A`
- `<Main>!J30` — `Exascale Compute (Red)`
- `<Main>!J31` — `Undead Dragon's Will - Mortal Weapon`
- `<Main>!J32` — `Atma of the Stream`
- `<Main>!K46` — `90`
- `<Main>!L11` — `N/A`
- `<Main>!L12` — `N/A`
- `<Main>!L13` — `N/A`
- `<Main>!L15` — `N/A`
- `<Main>!L26` — `11`
- `<Main>!L27` — `11`
- `<Main>!L29` — `11`
- `<Main>!L31` — `0`
- `<Main>!L32` — `Unique`
- `<Main>!L34` — `=VLOOKUP(I34,'<목록>'!Q76:S96,2,0)`
- `<Main>!L35` — `=VLOOKUP(I34,'<목록>'!Q76:S96,3,0)`
- `<Main>!L42` — `=TRUE()`
- `<Main>!M46` — `강초뎀 적용 이전`

## Important finding

The previous Python port was not 1:1. The workbook contains 405 formula nodes in the recursive direct-reference graph, plus range dependencies. In particular, `<계산기>!I33` is `=IF(I19=TRUE(),I30/I29,0)`, and its inputs come from the Encourage cooldown/duration chain. The correct implementation must preserve that chain rather than replacing it with a simplified uptime constant.
