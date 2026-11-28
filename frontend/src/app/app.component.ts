import {Component, HostListener, ViewChild} from '@angular/core';
import {DalilaComponent} from './dalila.component';
import {TouhemiComponent} from './touhemi/touhemi.component';

type Section='dalila'|'touhemi';
@Component({selector:'app-root',standalone:true,imports:[DalilaComponent,TouhemiComponent],templateUrl:'./app.component.html'})
export class AppComponent {
  @ViewChild(DalilaComponent) dalila?:DalilaComponent;
  @ViewChild(TouhemiComponent) touhemi?:TouhemiComponent;
  section:Section=window.location.hash==='#/touhemi'?'touhemi':'dalila';
  get rtl(){const language=this.section==='dalila'?this.dalila?.language:this.touhemi?.language;return language==='ar'||language==='tn-ar';}
  activate(section:Section){
    if(this.section===section)return;
    if(this.section==='dalila'&&this.dalila){
      if(this.dalila.speech.state.active&&!this.dalila.speech.state.stopping)this.dalila.speech.stop();
      this.dalila.selectedLot=null;
    }
    this.section=section;
    window.scrollTo({top:0});
  }
  @HostListener('window:hashchange') onHashChange(){
    if(window.location.hash==='#/touhemi')this.activate('touhemi');
    else if(window.location.hash==='#/dalila')this.activate('dalila');
  }
}
