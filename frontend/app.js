const API = "http://127.0.0.1:8000"


async function signup(){

const name = document.getElementById("name").value
const email = document.getElementById("email").value
const password = document.getElementById("password").value

await fetch(`${API}/signup`,{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({name,email,password})
})

alert("Account created")
window.location="login.html"
}



async function login(){

const email=document.getElementById("email").value
const password=document.getElementById("password").value

const res = await fetch(`${API}/login`,{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({email,password})
})

const data = await res.json()

localStorage.setItem("token",data.access_token)

window.location="todos.html"
}



async function addTodo(){

const text = document.getElementById("todoInput").value

const li=document.createElement("li")
li.innerHTML=text

document.getElementById("todoList").appendChild(li)

document.getElementById("todoInput").value=""
}



function logout(){

localStorage.removeItem("token")
window.location="login.html"

}