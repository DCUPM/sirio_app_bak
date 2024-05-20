import 'package:flutter/material.dart';

class CrearUsuario extends StatefulWidget {
  @override
  _CrearUsuarioState createState() => _CrearUsuarioState();
}

class _CrearUsuarioState extends State<CrearUsuario> {
  String _hogar = "1";
  String _rol = "1";

  @override
  Widget build(BuildContext context) {
    return Material(
      child: ListView(
        padding: EdgeInsets.all(16.0),
        children: <Widget>[
          TextField(
            decoration: InputDecoration(
              labelText: "Nombre",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "Apellidos",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "DNI/NIF",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "Fecha de nacimiento",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          DropdownButtonFormField<String>(
            value: _hogar,
            decoration: InputDecoration(
              labelText: "Hogar",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
            onChanged: (value) {
              setState(() {
                _hogar = value!;
              });
            },
            items: [
              DropdownMenuItem(
                child: Text("1"),
                value: "1",
              ),
              DropdownMenuItem(
                child: Text("2"),
                value: "2",
              ),
              DropdownMenuItem(
                child: Text("3"),
                value: "3",
              ),
            ],
          ),
          DropdownButtonFormField<String>(
            value: _rol,
            decoration: InputDecoration(
              labelText: "Rol",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
            onChanged: (value) {
              setState(() {
                _rol = value!;
              });
            },
            items: [
              DropdownMenuItem(
                child: Text("1"),
                value: "1",
              ),
              DropdownMenuItem(
                child: Text("2"),
                value: "2",
              ),
              DropdownMenuItem(
                child: Text("3"),
                value: "3",
              ),
            ],
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "Usuario",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "Contraseña",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          TextField(
            decoration: InputDecoration(
              labelText: "Confirmar contraseña",
              labelStyle: TextStyle(
                  fontFamily: 'PoppinsLight'),
            ),
          ),
          SizedBox(height: 30),
          ElevatedButton(
            onPressed: () {
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xff2d3f69),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(17.0),
              ),
              minimumSize: Size(double.infinity, 50),
            ),
            child: Text(
              'Crear usuario',
              style: TextStyle(
                fontFamily: 'PoppinsLight',
                color: Colors.white,
              ),
            ),
          ),
        ],
      ),
    );
  }
}