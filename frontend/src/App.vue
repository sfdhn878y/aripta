<template>
  <RouterView />
</template>

<style>
body {
  font-family: Arial, sans-serif;
  margin: 0;
  color: #243044;
  background: #f4f6f8;
}
#app {
  max-width: 1100px;
  margin: 0 auto;
  padding: 16px 20px 32px;
}
h1 {
  font-size: 22px;
  margin: 16px 0 8px;
  color: #1f3a5f;
}
h2 {
  font-size: 16px;
  margin: 0 0 8px;
  color: #1f3a5f;
}
p {
  margin: 6px 0;
}
a {
  color: #1f5f99;
}
input, select, textarea {
  padding: 6px 8px;
  margin: 4px 4px 4px 0;
  border: 1px solid #c5ced6;
  background: #fff;
}
button {
  padding: 6px 10px;
  margin: 4px 6px 4px 0;
  border: 1px solid #1f5f99;
  background: #1f5f99;
  color: #fff;
}
table {
  border-collapse: collapse;
  margin-top: 8px;
  width: 100%;
  background: #fff;
}
th, td {
  border: 1px solid #d5dde3;
  padding: 6px 8px;
  text-align: left;
}
th {
  background: #e7eef5;
}
.block {
  margin-bottom: 16px;
  padding: 12px 14px;
  background: #fff;
  border: 1px solid #d5dde3;
}
.nav {
  padding: 10px 0;
  margin-bottom: 8px;
  border-bottom: 2px solid #1f5f99;
}
.nav a {
  margin-right: 14px;
  color: #1f3a5f;
  text-decoration: none;
}
</style>
